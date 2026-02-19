# sales/management/commands/full_import_products.py
import os
import pandas as pd
from django.core.management.base import BaseCommand
from django.core.files.storage import default_storage
from categories.models import Category
from sales.models import Product
import json
from django.utils import timezone

class Command(BaseCommand):
    help = '完整重新导入所有商品数据'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')
        parser.add_argument(
            '--backup',
            action='store_true',
            help='在删除前备份数据',
        )
        parser.add_argument(
            '--keep-images',
            action='store_true',
            help='保留商品图片',
        )

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        backup = options['backup']
        keep_images = options['keep_images']
        
        if not os.path.exists(excel_file):
            self.stdout.write(self.style.ERROR(f'❌ 文件不存在: {excel_file}'))
            return

        # 步骤1：备份现有数据（可选）
        if backup:
            self.backup_products()

        # 步骤2：清空现有数据
        self.stdout.write('🗑️  清空现有商品数据...')
        deleted_count = self.delete_all_products(keep_images)
        self.stdout.write(f'✅ 已删除 {deleted_count} 个商品')

        # 步骤3：重新创建分类（清空后重新创建）
        self.stdout.write('📁 重新创建分类...')
        self.recreate_categories(excel_file)

        # 步骤4：导入所有商品
        self.stdout.write('📦 开始导入所有商品...')
        result = self.import_all_products(excel_file)
        
        self.stdout.write(self.style.SUCCESS(
            f'\n🎉 完整重新导入完成! '
            f'成功导入: {result["imported"]}, 错误: {result["errors"]}'
        ))

    def delete_all_products(self, keep_images):
        """删除所有商品"""
        products = Product.objects.all()
        total_count = products.count()
        
        if total_count == 0:
            self.stdout.write('📦 数据库中没有商品数据')
            return 0

        # 逐个删除以处理图片文件
        deleted_count = 0
        for product in products:
            # 删除图片文件（可选）
            if not keep_images and product.image:
                try:
                    if default_storage.exists(product.image.name):
                        default_storage.delete(product.image.name)
                except Exception as e:
                    self.stdout.write(f'⚠️ 删除图片失败: {product.image.name} - {e}')
            
            product.delete()
            deleted_count += 1
            
            if deleted_count % 100 == 0:
                self.stdout.write(f'⏳ 已删除 {deleted_count}/{total_count} 个商品...')
        
        return deleted_count

    def recreate_categories(self, excel_file):
        """从Excel文件重新创建分类"""
        try:
            df = pd.read_excel(excel_file)
            
            # 获取所有唯一的分类名称
            category_names = set()
            for col in ['类别', '产品小类', '分类']:
                if col in df.columns:
                    valid_categories = df[col].dropna().unique()
                    category_names.update([str(name).strip() for name in valid_categories if str(name).strip()])
            
            self.stdout.write(f'📋 发现 {len(category_names)} 个分类')
            
            # 清空现有分类（可选，谨慎操作）
            # Category.objects.all().delete()
            
            # 创建分类
            created_count = 0
            for category_name in category_names:
                if category_name:  # 确保不是空字符串
                    category, created = Category.objects.get_or_create(
                        name=category_name,
                        defaults={
                            'description': category_name,
                            'is_active': True
                        }
                    )
                    if created:
                        created_count += 1
            
            self.stdout.write(f'✅ 创建了 {created_count} 个新分类')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ 创建分类失败: {e}'))

    def import_all_products(self, excel_file):
        """导入所有商品"""
        try:
            df = pd.read_excel(excel_file)
            self.stdout.write(f'📊 读取到 {len(df)} 行数据')
            
            imported_count = 0
            error_count = 0
            
            for index, row in df.iterrows():
                try:
                    row_num = index + 2
                    
                    # 处理商品数据
                    product_data = self.process_product_row(row)
                    if not product_data:
                        error_count += 1
                        continue
                    
                    # 创建商品
                    Product.objects.create(**product_data)
                    imported_count += 1
                    
                    if imported_count % 100 == 0:
                        self.stdout.write(f'⏳ 已导入 {imported_count} 个商品...')
                    
                    self.stdout.write(f'✅ 导入: {product_data["name"]} - ¥{product_data["price"]}')
                    
                except Exception as e:
                    error_count += 1
                    self.stdout.write(f'❌ 第{row_num}行导入失败: {e}')
            
            return {
                'imported': imported_count,
                'errors': error_count
            }
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ 导入过程失败: {e}'))
            return {'imported': 0, 'errors': len(df)}

    def process_product_row(self, row):
        """处理单行商品数据"""
        # 获取必要字段
        product_code = self.get_value(row, ['货号', '商品编码', '编码'])
        product_name = self.get_value(row, ['产品名称', '商品名称', '名称'])
        
        if not product_code or pd.isna(product_code) or not product_name or pd.isna(product_name):
            return None

        # 处理分类
        category_name = self.get_value(row, ['类别', '产品小类', '分类'])
        category = None
        if category_name and not pd.isna(category_name):
            try:
                category = Category.objects.get(name=str(category_name))
            except Category.DoesNotExist:
                # 如果分类不存在，创建它
                category = Category.objects.create(
                    name=str(category_name),
                    description=str(category_name),
                    is_active=True
                )
                self.stdout.write(f'📁 创建新分类: {category_name}')

        # 处理价格
        price_value = self.get_value(row, ['标准售价', '售价', '价格'])
        try:
            price = float(price_value) if not pd.isna(price_value) else 0.0
        except (ValueError, TypeError):
            price = 0.0
            self.stdout.write(f'⚠️ 价格修复: {price_value} -> 0.0')

        # 处理库存
        stock_value = self.get_value(row, ['库存数', '库存数量', '库存'])
        try:
            stock_quantity = int(float(stock_value)) if not pd.isna(stock_value) else 0
        except (ValueError, TypeError):
            stock_quantity = 0

        return {
            'brand': self.get_value(row, ['品牌', 'Brand']) or '',
            'category': category,
            'product_code': str(product_code),
            'name': str(product_name),
            'specification': self.get_value(row, ['规格', '规格说明']) or '',
            'unit': self.get_value(row, ['单位', '计量单位']) or '个',
            'price': price,
            'stock_quantity': stock_quantity,
            'description': self.get_value(row, ['描述', '商品描述']) or '',
            'notes': self.get_value(row, ['备注', '说明']) or '',
            'is_active': True
        }

    def backup_products(self):
        """备份现有商品数据"""
        self.stdout.write('💾 备份现有商品数据...')
        products = Product.objects.all()
        
        backup_data = []
        for product in products:
            backup_data.append({
                'product_code': product.product_code,
                'name': product.name,
                'specification': product.specification,
                'price': float(product.price),
                'stock_quantity': product.stock_quantity,
                'category': product.category.name if product.category else '',
                'brand': product.brand,
                'unit': product.unit,
                'description': product.description,
                'notes': product.notes,
                'is_active': product.is_active,
                'created_at': product.created_at.isoformat() if product.created_at else None
            })
        
        # 保存备份文件
        timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
        backup_file = f'products_backup_{timestamp}.json'
        
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, ensure_ascii=False, indent=2)
        
        self.stdout.write(f'✅ 数据已备份到: {backup_file}')

    def get_value(self, row, possible_keys):
        """从行数据中获取值"""
        for key in possible_keys:
            if key in row and not pd.isna(row[key]):
                return row[key]
        return None