# sales/management/commands/ultimate_import_products.py
import pandas as pd
from django.core.management.base import BaseCommand
from categories.models import Category
from sales.models import Product

class Command(BaseCommand):
    help = '终极修复导入 - 处理所有问题'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        
        self.stdout.write('🚀 开始终极修复导入...')
        
        # 步骤1：修复重复商品
        self.fix_duplicate_products()
        
        # 步骤2：导入所有商品
        df = pd.read_excel(excel_file)
        result = self.import_all_products_fixed(df)
        
        self.stdout.write(self.style.SUCCESS(
            f'🎉 终极导入完成! 成功: {result["imported"]}, 更新: {result["updated"]}, 错误: {result["errors"]}'
        ))

    def fix_duplicate_products(self):
        """修复重复商品问题"""
        self.stdout.write('🔧 修复重复商品...')
        
        from django.db.models import Count
        duplicates = Product.objects.values('product_code', 'specification').annotate(
            count=Count('id')
        ).filter(count__gt=1)
        
        deleted_count = 0
        for dup in duplicates:
            # 获取重复的商品
            duplicate_products = Product.objects.filter(
                product_code=dup['product_code'],
                specification=dup['specification']
            )
            
            # 保留最新的一个，删除其他的
            keep_product = duplicate_products.latest('created_at')
            delete_products = duplicate_products.exclude(id=keep_product.id)
            
            deleted_count += delete_products.count()
            delete_products.delete()
            
            self.stdout.write(f'   修复: {dup["product_code"]} ({dup["specification"]}) - 保留1个，删除{delete_products.count()}个')
        
        self.stdout.write(f'✅ 已删除 {deleted_count} 个重复商品')

    def import_all_products_fixed(self, df):
        """修复所有问题后导入"""
        imported_count = 0
        updated_count = 0
        error_count = 0
        
        for index, row in df.iterrows():
            try:
                row_num = index + 2
                
                # 处理商品数据（修复所有问题）
                product_data = self.fix_all_issues(row)
                if not product_data:
                    error_count += 1
                    continue
                
                # 检查是否存在
                existing_products = Product.objects.filter(
                    product_code=product_data['product_code'],
                    specification=product_data['specification']
                )
                
                if existing_products.exists():
                    # 更新现有商品
                    product = existing_products.first()
                    for field, value in product_data.items():
                        setattr(product, field, value)
                    product.save()
                    updated_count += 1
                    self.stdout.write(f'🔄 更新: {product_data["name"]}')
                else:
                    # 创建新商品
                    Product.objects.create(**product_data)
                    imported_count += 1
                    self.stdout.write(f'✅ 导入: {product_data["name"]}')
                
                # 进度显示
                total_processed = imported_count + updated_count
                if total_processed % 100 == 0:
                    self.stdout.write(f'⏳ 已处理 {total_processed}/{len(df)} 行...')
                    
            except Exception as e:
                error_count += 1
                self.stdout.write(f'❌ 第{row_num}行失败: {e}')
        
        return {
            'imported': imported_count,
            'updated': updated_count,
            'errors': error_count
        }

    def fix_all_issues(self, row):
        """修复所有数据问题"""
        # 修复货号
        product_code = self.get_value(row, ['货号', '商品编码', '编码'])
        if not product_code or pd.isna(product_code):
            self.stdout.write('⚠️ 跳过: 货号为空')
            return None
        product_code = str(product_code).strip()
        
        # 修复产品名称
        product_name = self.get_value(row, ['产品名称', '商品名称', '名称'])
        if not product_name or pd.isna(product_name):
            product_name = f'未命名商品_{product_code}'
        else:
            product_name = str(product_name).strip()
        
        # 修复规格
        specification = self.get_value(row, ['规格', '规格说明'])
        specification = str(specification).strip() if specification and not pd.isna(specification) else ''
        
        # 修复价格（处理逗号）
        price_value = self.get_value(row, ['标准售价', '售价', '价格'])
        price = self.fix_price(price_value)
        if price is None:
            self.stdout.write(f'⚠️ 跳过 {product_name}: 价格无法修复: {price_value}')
            return None
        
        # 修复库存
        stock_value = self.get_value(row, ['库存数', '库存数量', '库存'])
        stock_quantity = self.fix_stock(stock_value)
        
        # 处理分类
        category_name = self.get_value(row, ['类别', '产品小类', '分类'])
        category = None
        if category_name and not pd.isna(category_name):
            category_name = str(category_name).strip()
            if category_name:
                category, _ = Category.objects.get_or_create(
                    name=category_name,
                    defaults={'description': category_name, 'is_active': True}
                )
        
        return {
            'brand': self.get_value(row, ['品牌', 'Brand']) or '',
            'category': category,
            'product_code': product_code,
            'name': product_name,
            'specification': specification,
            'unit': self.get_value(row, ['单位', '计量单位']) or '个',
            'price': price,
            'stock_quantity': stock_quantity,
            'description': self.get_value(row, ['描述', '商品描述']) or '',
            'notes': self.get_value(row, ['备注', '说明']) or '',
            'is_active': True
        }

    def fix_price(self, price_value):
        """修复价格格式（处理逗号）"""
        if pd.isna(price_value):
            return 0.0
        
        try:
            # 处理带逗号的价格，如 "2,062.50"
            if isinstance(price_value, str):
                # 移除逗号
                price_value = price_value.replace(',', '')
            return float(price_value)
        except (ValueError, TypeError) as e:
            self.stdout.write(f'⚠️ 价格修复失败: {price_value} -> {e}')
            return None

    def fix_stock(self, stock_value):
        """修复库存格式"""
        if pd.isna(stock_value):
            return 0
        
        try:
            if isinstance(stock_value, str):
                # 移除可能的逗号
                stock_value = stock_value.replace(',', '')
            return int(float(stock_value))
        except (ValueError, TypeError):
            return 0

    def get_value(self, row, possible_keys):
        for key in possible_keys:
            if key in row and not pd.isna(row[key]):
                return row[key]
        return None