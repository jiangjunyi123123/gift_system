"""
根据商品图片对商品进行归类
将共用同一张图片的不同型号商品归为一类，其他商品作为主商品的规格变体

运行方式: python group_products_by_image.py
"""
import os
import django
import hashlib
from collections import defaultdict
from django.db import transaction
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()

from products.models import Product, ProductVariant


class ProductImageGrouper:
    """根据图片对商品进行分组和归类"""
    
    def __init__(self, dry_run=True):
        """
        初始化
        :param dry_run: 如果为True，只显示分析结果，不实际修改数据库
        """
        self.dry_run = dry_run
        self.stats = {
            'total_products': 0,
            'products_with_image': 0,
            'image_groups': 0,
            'products_to_merge': 0,
            'variants_created': 0,
            'products_deactivated': 0,
        }
    
    def get_image_key(self, product, use_hash=False):
        """
        获取商品的图片唯一标识
        :param product: 商品对象
        :param use_hash: 是否使用图片内容的hash（更准确但较慢）
        """
        if not product.image:
            return None
        
        try:
            # 方法1: 使用图片内容的hash（最准确，能识别内容相同但文件名不同的图片）
            if use_hash and hasattr(product.image, 'path'):
                file_path = product.image.path
                if os.path.exists(file_path):
                    try:
                        with open(file_path, 'rb') as f:
                            file_hash = hashlib.md5(f.read()).hexdigest()
                        return f"hash:{file_hash}"
                    except:
                        pass
            
            # 方法2: 使用实际文件路径（快速）
            if hasattr(product.image, 'path'):
                file_path = product.image.path
                if os.path.exists(file_path):
                    normalized_path = os.path.normpath(file_path).lower()
                    return normalized_path
            
            # 方法3: 使用图片路径字符串
            image_path = str(product.image)
            if image_path:
                normalized_path = image_path.replace('media/', '').replace('\\', '/').strip('/')
                filename = os.path.basename(normalized_path)
                return filename.lower() if filename else normalized_path.lower()
        except Exception as e:
            # 如果出错，使用图片路径字符串作为fallback
            try:
                image_path = str(product.image)
                if image_path:
                    normalized_path = image_path.replace('media/', '').replace('\\', '/').strip('/')
                    filename = os.path.basename(normalized_path)
                    return filename.lower() if filename else normalized_path.lower()
            except:
                pass
        
        return None
    
    def group_products_by_image(self, use_hash=False):
        """按图片对商品进行分组"""
        print("🔍 开始分析商品图片...")
        if use_hash:
            print("   使用图片内容hash进行比较（较慢但更准确）...")
        else:
            print("   使用文件路径进行比较（快速）...")
        
        # 获取所有有图片的商品
        products_with_image = Product.objects.exclude(image='').exclude(image__isnull=True)
        self.stats['total_products'] = Product.objects.count()
        self.stats['products_with_image'] = products_with_image.count()
        
        print(f"📊 总商品数: {self.stats['total_products']}")
        print(f"📊 有图片的商品数: {self.stats['products_with_image']}")
        
        # 按图片分组
        image_groups = defaultdict(list)
        processed = 0
        for product in products_with_image:
            image_key = self.get_image_key(product, use_hash=use_hash)
            if image_key:
                image_groups[image_key].append(product)
            processed += 1
            if processed % 100 == 0:
                print(f"   已处理 {processed}/{self.stats['products_with_image']} 个商品...")
        
        # 过滤出有多个商品的组（共用图片的商品）
        shared_image_groups = {k: v for k, v in image_groups.items() if len(v) > 1}
        self.stats['image_groups'] = len(shared_image_groups)
        
        print(f"📊 共用图片的商品组数: {self.stats['image_groups']}")
        print(f"\n{'='*80}\n")
        
        return shared_image_groups
    
    def select_main_product(self, products):
        """
        从一组商品中选择一个作为主商品
        策略：优先选择最早创建的，如果相同则选择库存最多的
        """
        if not products:
            return None
        
        # 按创建时间排序，最早创建的优先
        sorted_products = sorted(products, key=lambda p: (p.created_at, -p.stock_quantity))
        return sorted_products[0]
    
    def merge_products_to_variants(self, image_groups):
        """
        将共用图片的商品合并，其他商品作为主商品的规格变体
        """
        print("🔄 开始合并商品...\n")
        
        merged_count = 0
        variant_count = 0
        
        for image_path, products in image_groups.items():
            if len(products) <= 1:
                continue
            
            # 选择主商品
            main_product = self.select_main_product(products)
            other_products = [p for p in products if p.id != main_product.id]
            
            print(f"\n📦 图片组: {image_path}")
            print(f"   ┌─ 主商品: {main_product.name}")
            print(f"   │  货号: {main_product.product_code}")
            print(f"   │  规格: {main_product.specification or '无'}")
            print(f"   │  价格: ¥{main_product.price}")
            print(f"   │  库存: {main_product.stock_quantity}")
            print(f"   └─ 需要合并的商品数: {len(other_products)}")
            
            if not self.dry_run:
                with transaction.atomic():
                    # 为每个其他商品创建规格变体
                    for other_product in other_products:
                        print(f"   ➡️  合并: {other_product.name} ({other_product.product_code})")
                        print(f"      规格: {other_product.specification or '无'}")
                        print(f"      价格: ¥{other_product.price} → 将作为规格变体")
                        print(f"      库存: {other_product.stock_quantity} → 将合并到主商品")
                        
                        # 检查是否已存在相同的规格变体
                        existing_variant = main_product.variants.filter(
                            specification=other_product.specification or '默认规格'
                        ).first()
                        
                        if existing_variant:
                            print(f"      ⚠️  规格变体已存在，更新价格和库存")
                            existing_variant.price = other_product.price
                            existing_variant.stock_quantity += other_product.stock_quantity
                            existing_variant.save()
                        else:
                            # 创建新的规格变体
                            ProductVariant.objects.create(
                                product=main_product,
                                specification=other_product.specification or '默认规格',
                                price=other_product.price,
                                stock_quantity=other_product.stock_quantity,
                                is_default=False,
                                is_active=other_product.is_active
                            )
                            variant_count += 1
                            print(f"      ✅ 已创建规格变体")
                        
                        # 将原商品的库存合并到主商品（如果需要）
                        if other_product.stock_quantity > 0:
                            main_product.stock_quantity += other_product.stock_quantity
                        
                        # 停用原商品（不删除，保留数据）
                        other_product.is_active = False
                        other_product.save()
                        self.stats['products_deactivated'] += 1
                        print(f"      ✅ 原商品已停用")
                    
                    # 保存主商品的更新
                    main_product.save()
                    merged_count += 1
            else:
                # 预览模式，只显示信息
                for other_product in other_products:
                    print(f"   ➡️  将合并: {other_product.name} ({other_product.product_code})")
                    print(f"      规格: {other_product.specification or '无'}")
                    print(f"      价格: ¥{other_product.price}")
                    print(f"      库存: {other_product.stock_quantity}")
        
        self.stats['products_to_merge'] = merged_count
        self.stats['variants_created'] = variant_count
        
        return merged_count, variant_count
    
    def generate_report(self, image_groups):
        """生成分析报告"""
        print(f"\n{'='*80}")
        print("📋 分析报告")
        print(f"{'='*80}\n")
        
        print(f"总商品数: {self.stats['total_products']}")
        print(f"有图片的商品数: {self.stats['products_with_image']}")
        print(f"共用图片的商品组数: {self.stats['image_groups']}")
        
        if self.dry_run:
            print(f"\n⚠️  当前为预览模式，不会修改数据库")
            print(f"   如需实际执行，请设置 dry_run=False")
        else:
            print(f"\n✅ 已合并商品组数: {self.stats['products_to_merge']}")
            print(f"✅ 创建的规格变体数: {self.stats['variants_created']}")
            print(f"✅ 停用的商品数: {self.stats['products_deactivated']}")
        
        # 显示前10个最大的组
        print(f"\n📊 前10个最大的共用图片组:")
        sorted_groups = sorted(image_groups.items(), key=lambda x: len(x[1]), reverse=True)
        for i, (image_path, products) in enumerate(sorted_groups[:10], 1):
            print(f"   {i}. {image_path}: {len(products)} 个商品")
            main_product = self.select_main_product(products)
            print(f"      主商品: {main_product.name} ({main_product.product_code})")
    
    def run(self, use_hash=False):
        """执行主要流程"""
        try:
            # 1. 按图片分组（先尝试快速方法）
            image_groups = self.group_products_by_image(use_hash=use_hash)
            
            if not image_groups:
                if not use_hash:
                    print("\n💡 使用文件路径未发现共用图片，尝试使用图片内容hash进行比较...")
                    print("   （这可能需要一些时间，请耐心等待）\n")
                    image_groups = self.group_products_by_image(use_hash=True)
                
                if not image_groups:
                    print("✅ 没有发现共用图片的商品")
                    print("\n💡 可能的原因:")
                    print("   1. 每个商品确实都有不同的图片")
                    print("   2. 图片文件名不同但内容可能相同（需要人工检查）")
                    return
            
            # 2. 合并商品
            merged_count, variant_count = self.merge_products_to_variants(image_groups)
            
            # 3. 生成报告
            self.generate_report(image_groups)
            
            if self.dry_run:
                print(f"\n💡 提示: 要实际执行合并，请修改脚本中的 dry_run=False")
            
        except Exception as e:
            print(f"\n❌ 发生错误: {str(e)}")
            import traceback
            traceback.print_exc()


def main():
    """主函数"""
    print("="*80)
    print("🖼️  商品图片归类工具")
    print("="*80)
    print("\n此工具将根据商品图片对商品进行归类")
    print("共用同一张图片的不同型号商品将被合并为一个主商品")
    print("其他商品将作为主商品的规格变体\n")
    print("📝 使用说明:")
    print("   1. 默认运行在预览模式（dry_run=True），只显示分析结果，不修改数据库")
    print("   2. 查看预览结果后，如果确认无误，请修改脚本中的 dry_run=False 来实际执行")
    print("   3. 合并规则:")
    print("      - 选择最早创建的商品作为主商品")
    print("      - 其他商品将作为主商品的规格变体")
    print("      - 原商品将被停用（is_active=False），但不会删除数据")
    print("      - 库存将合并到主商品\n")
    
    # 默认使用预览模式，避免误操作
    # 如果要实际执行，请将 dry_run 设置为 False
    grouper = ProductImageGrouper(dry_run=True)
    # 如果快速方法没找到，会自动尝试使用图片hash（较慢但更准确）
    grouper.run(use_hash=False)


if __name__ == '__main__':
    main()

