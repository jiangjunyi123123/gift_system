# sales/management/commands/import_products_fixed_prices.py
import os
import pandas as pd
from django.core.management.base import BaseCommand
from categories.models import Category
from sales.models import Product

class Command(BaseCommand):
    help = '导入商品数据 - 自动修复价格问题'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')
        parser.add_argument(
            '--fix-zero-prices',
            action='store_true',
            help='将无效价格自动修复为0',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='模拟运行',
        )

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        fix_zero_prices = options['fix_zero_prices']
        dry_run = options['dry_run']
        
        df = pd.read_excel(excel_file)
        
        self.stdout.write(f'📊 总行数: {len(df)}')
        
        # 分析价格问题
        price_issues = self.analyze_price_issues(df)
        
        imported_count = 0
        updated_count = 0
        error_count = 0
        fixed_price_count = 0

        for index, row in df.iterrows():
            try:
                row_num = index + 2
                
                # 处理数据
                product_data = self.process_row_with_price_fix(row, fix_zero_prices)
                
                if product_data.get('price_fixed', False):
                    fixed_price_count += 1
                    self.stdout.write(f'🔧 第{row_num}行价格已修复: {row["标准售价"]} -> {product_data["price"]}')

                if not product_data:
                    error_count += 1
                    continue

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
                            if field != 'price_fixed':  # 跳过标记字段
                                setattr(product, field, value)
                        product.save()
                    
                    updated_count += 1
                    self.stdout.write(f'🔄 更新: {product_data["name"]} - ¥{product_data["price"]}')
                else:
                    # 创建新商品
                    if not dry_run:
                        # 移除标记字段
                        data_to_save = {k: v for k, v in product_data.items() if k != 'price_fixed'}
                        Product.objects.create(**data_to_save)
                    
                    imported_count += 1
                    self.stdout.write(f'✅ 导入: {product_data["name"]} - ¥{product_data["price"]}')

            except Exception as e:
                error_count += 1
                self.stdout.write(f'❌ 第{row_num}行失败: {e}')

        # 输出统计信息
        self.stdout.write('\n' + '='*50)
        self.stdout.write('📈 导入统计:')
        self.stdout.write(f'   总行数: {len(df)}')
        self.stdout.write(f'   成功导入: {imported_count}')
        self.stdout.write(f'   成功更新: {updated_count}')
        self.stdout.write(f'   修复价格: {fixed_price_count}')
        self.stdout.write(f'   错误数量: {error_count}')
        
        if dry_run:
            self.stdout.write(self.style.WARNING('🧪 模拟运行完成 - 未保存数据'))
        else:
            self.stdout.write(self.style.SUCCESS('🎉 导入完成!'))

    def analyze_price_issues(self, df):
        """分析价格问题"""
        self.stdout.write('\n🔍 价格问题分析:')
        
        price_issues = []
        for index, row in df.iterrows():
            price_value = row.get('标准售价')
            if not self.is_valid_price(price_value):
                price_issues.append({
                    'row': index + 2,
                    'value': price_value,
                    'product_name': row.get('产品名称', '未知商品'),
                    'product_code': row.get('货号', '未知货号')
                })
        
        self.stdout.write(f'   发现 {len(price_issues)} 个价格问题:')
        for issue in price_issues[:10]:  # 显示前10个问题
            self.stdout.write(f'     第{issue["row"]}行: {issue["product_name"]} - 价格: {issue["value"]}')
        
        if len(price_issues) > 10:
            self.stdout.write(f'     ... 还有 {len(price_issues) - 10} 个问题')
        
        return price_issues

    def process_row_with_price_fix(self, row, fix_zero_prices):
        """处理单行数据，修复价格问题"""
        # 获取必要字段
        product_code = self.get_value(row, ['货号', '商品编码', '编码'])
        product_name = self.get_value(row, ['产品名称', '商品名称', '名称'])
        
        if not product_code or pd.isna(product_code) or not product_name or pd.isna(product_name):
            return None

        # 处理价格 - 自动修复无效价格
        price_value = self.get_value(row, ['标准售价', '售价', '价格'])
        price_fixed = False
        
        if not self.is_valid_price(price_value):
            if fix_zero_prices:
                price = 0.0
                price_fixed = True
            else:
                # 跳过无效价格的行
                return None
        else:
            price = float(price_value)

        # 处理分类
        category_name = self.get_value(row, ['类别', '产品小类', '分类'])
        category = None
        if category_name and not pd.isna(category_name):
            category, _ = Category.objects.get_or_create(
                name=str(category_name),
                defaults={'description': str(category_name), 'is_active': True}
            )

        # 返回商品数据
        return {
            'brand': self.get_value(row, ['品牌', 'Brand']) or '',
            'category': category,
            'product_code': str(product_code),
            'name': str(product_name),
            'specification': self.get_value(row, ['规格', '规格说明']) or '',
            'unit': self.get_value(row, ['单位', '计量单位']) or '个',
            'price': price,
            'stock_quantity': self.safe_int(self.get_value(row, ['库存数', '库存数量', '库存']), 0),
            'description': self.get_value(row, ['描述', '商品描述']) or '',
            'notes': self.get_value(row, ['备注', '说明']) or '',
            'is_active': True,
            'price_fixed': price_fixed  # 标记是否修复了价格
        }

    def is_valid_price(self, value):
        """检查价格是否有效"""
        if pd.isna(value):
            return False
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False

    def safe_int(self, value, default=0):
        """安全转换为整数"""
        try:
            return int(float(value)) if value and not pd.isna(value) else default
        except:
            return default

    def get_value(self, row, possible_keys):
        """从行数据中获取值"""
        for key in possible_keys:
            if key in row and not pd.isna(row[key]):
                return row[key]
        return None