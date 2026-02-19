# sales/management/commands/import_products_final.py
import os
import pandas as pd
from django.core.management.base import BaseCommand
from categories.models import Category
from sales.models import Product

class Command(BaseCommand):
    help = '从Excel文件导入商品数据 - 修复分类重复问题'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')
        parser.add_argument(
            '--sheet-name',
            type=str,
            default=0,
            help='工作表名称'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='模拟运行',
        )

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        sheet_name = options['sheet_name']
        dry_run = options['dry_run']
        
        if not os.path.exists(excel_file):
            self.stdout.write(self.style.ERROR(f'❌ 文件不存在: {excel_file}'))
            return

        try:
            # 读取Excel文件
            self.stdout.write(f'📖 正在读取Excel文件: {excel_file}')
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            # 显示数据预览
            self.stdout.write(f'📊 找到 {len(df)} 行数据')
            self.stdout.write('列名: ' + ', '.join(df.columns.tolist()))
            
        except ImportError:
            self.stdout.write(self.style.ERROR('❌ 需要安装 pandas 和 openpyxl'))
            self.stdout.write('请运行: pip install pandas openpyxl')
            return
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ 读取Excel文件失败: {e}'))
            return

        imported_count = 0
        updated_count = 0
        error_count = 0

        # 先处理分类重复问题
        self.fix_duplicate_categories()

        # 处理每一行数据
        for index, row in df.iterrows():
            try:
                row_num = index + 2
                
                # 根据你的Product模型字段进行映射
                mapping = {
                    'brand': self.get_value(row, ['品牌', 'Brand']),
                    'category_name': self.get_value(row, ['类别', '产品小类', '分类', 'Category']),
                    'product_code': self.get_value(row, ['货号', '商品编码', '编码', 'ProductCode']),
                    'name': self.get_value(row, ['产品名称', '商品名称', '名称', 'ProductName']),
                    'specification': self.get_value(row, ['规格', '规格说明', 'Specification']),
                    'unit': self.get_value(row, ['单位', '计量单位', 'Unit']),
                    'price': self.get_value(row, ['标准售价', '售价', '价格', 'Price']),
                    'stock_quantity': self.get_value(row, ['库存数', '库存数量', '库存', 'Stock']),
                    'description': self.get_value(row, ['描述', '商品描述', 'Description']),
                    'notes': self.get_value(row, ['备注', '说明', 'Notes']),
                }

                # 验证必要字段
                if not mapping['product_code'] or pd.isna(mapping['product_code']):
                    self.stdout.write(self.style.WARNING(f'⚠️ 第{row_num}行跳过: 货号为空'))
                    continue
                
                if not mapping['name'] or pd.isna(mapping['name']):
                    self.stdout.write(self.style.WARNING(f'⚠️ 第{row_num}行跳过: 产品名称为空'))
                    continue

                # 处理分类 - 修复重复问题
                category = self.get_or_create_category_safe(mapping['category_name'])

                # 处理价格和库存
                try:
                    price = float(mapping['price']) if mapping['price'] and not pd.isna(mapping['price']) else 0.0
                except (ValueError, TypeError):
                    self.stdout.write(self.style.WARNING(f'⚠️ 第{row_num}行价格格式错误: {mapping["price"]}'))
                    price = 0.0

                try:
                    stock_quantity = int(mapping['stock_quantity']) if mapping['stock_quantity'] and not pd.isna(mapping['stock_quantity']) else 0
                except (ValueError, TypeError):
                    self.stdout.write(self.style.WARNING(f'⚠️ 第{row_num}行库存格式错误: {mapping["stock_quantity"]}'))
                    stock_quantity = 0

                # 准备Product模型数据
                product_data = {
                    'brand': str(mapping['brand']) if mapping['brand'] and not pd.isna(mapping['brand']) else '',
                    'category': category,
                    'product_code': str(mapping['product_code']),
                    'name': str(mapping['name']),
                    'specification': str(mapping['specification']) if mapping['specification'] and not pd.isna(mapping['specification']) else '',
                    'unit': str(mapping['unit']) if mapping['unit'] and not pd.isna(mapping['unit']) else '',
                    'price': price,
                    'stock_quantity': stock_quantity,
                    'description': str(mapping['description']) if mapping['description'] and not pd.isna(mapping['description']) else '',
                    'notes': str(mapping['notes']) if mapping['notes'] and not pd.isna(mapping['notes']) else '',
                    'is_active': True
                }

                # 检查商品是否已存在
                existing_products = Product.objects.filter(
                    product_code=product_data['product_code'],
                    specification=product_data['specification']
                )
                
                if existing_products.exists():
                    # 更新现有商品
                    product = existing_products.first()
                    if not dry_run:
                        for field, value in product_data.items():
                            setattr(product, field, value)
                        product.save()
                    
                    updated_count += 1
                    self.stdout.write(f'🔄 更新: {product_data["name"]} ({product_data["specification"]})')
                else:
                    # 创建新商品
                    if not dry_run:
                        Product.objects.create(**product_data)
                    
                    imported_count += 1
                    self.stdout.write(f'✅ 导入: {product_data["name"]} ({product_data["specification"]})')

            except Exception as e:
                error_count += 1
                self.stdout.write(
                    self.style.ERROR(f'❌ 第{row_num}行处理失败: {str(e)}')
                )

        # 输出结果
        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    f'\n🧪 模拟运行完成! 将导入: {imported_count}, 更新: {updated_count}, 错误: {error_count}'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n🎉 导入完成! 成功导入: {imported_count}, 更新: {updated_count}, 错误: {error_count}'
                )
            )

    def fix_duplicate_categories(self):
        """修复分类重复问题"""
        self.stdout.write('🔧 检查分类重复问题...')
        
        # 找出所有重复的分类名称
        from django.db.models import Count
        duplicates = Category.objects.values('name').annotate(
            count=Count('id')
        ).filter(count__gt=1)
        
        for dup in duplicates:
            category_name = dup['name']
            self.stdout.write(f'⚠️  发现重复分类: {category_name} ({dup["count"]}个)')
            
            # 获取所有重复的分类
            duplicate_categories = Category.objects.filter(name=category_name)
            
            # 保留第一个，删除其他的
            keep_category = duplicate_categories.first()
            delete_categories = duplicate_categories.exclude(id=keep_category.id)
            
            deleted_count = delete_categories.count()
            delete_categories.delete()
            
            self.stdout.write(f'   ✅ 保留1个，删除 {deleted_count} 个重复分类')

    def get_or_create_category_safe(self, category_name):
        """安全地获取或创建分类，处理重复问题"""
        if not category_name or pd.isna(category_name):
            return None
        
        category_name = str(category_name).strip()
        if not category_name:
            return None
        
        try:
            # 先尝试获取
            categories = Category.objects.filter(name=category_name)
            if categories.exists():
                # 如果有多个，返回第一个
                if categories.count() > 1:
                    self.stdout.write(f'⚠️  分类 "{category_name}" 有多个，使用第一个')
                return categories.first()
            else:
                # 创建新分类
                category = Category.objects.create(
                    name=category_name,
                    description=category_name,
                    is_active=True
                )
                self.stdout.write(f'📁 创建新分类: {category_name}')
                return category
                
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'⚠️ 处理分类失败 "{category_name}": {e}'))
            return None

    def get_value(self, row, possible_keys, default=None):
        """从行数据中获取值，尝试多个可能的列名"""
        for key in possible_keys:
            if key in row and not pd.isna(row[key]):
                return row[key]
        return default