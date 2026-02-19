# sales/management/commands/diagnose_missing_products.py
import pandas as pd
from django.core.management.base import BaseCommand
from sales.models import Product

class Command(BaseCommand):
    help = '诊断缺失的152个商品'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        
        df = pd.read_excel(excel_file)
        
        self.stdout.write(f'📊 Excel总行数: {len(df)}')
        self.stdout.write(f'📦 数据库商品数: {Product.objects.count()}')
        self.stdout.write(f'❌ 缺失商品数: {len(df) - Product.objects.count()}')
        
        # 找出缺失的商品
        self.find_missing_products(df)

    def find_missing_products(self, df):
        """找出缺失的商品"""
        self.stdout.write('\n🔍 查找缺失的商品...')
        
        missing_products = []
        
        for index, row in df.iterrows():
            row_num = index + 2
            
            product_code = str(row.get('货号', '')).strip()
            specification = str(row.get('规格', '')).strip()
            product_name = str(row.get('产品名称', '')).strip()
            
            if not product_code:
                continue
                
            # 检查是否在数据库中
            exists = Product.objects.filter(
                product_code=product_code,
                specification=specification
            ).exists()
            
            if not exists:
                missing_products.append({
                    'row': row_num,
                    'product_code': product_code,
                    'product_name': product_name,
                    'specification': specification,
                    'price': row.get('标准售价'),
                    'stock': row.get('库存数')
                })
        
        self.stdout.write(f'📋 找到 {len(missing_products)} 个缺失商品:')
        
        # 按问题类型分类
        issue_types = {
            'special_chars': [],
            'long_names': [],
            'duplicate_codes': [],
            'other': []
        }
        
        for product in missing_products[:50]:  # 只显示前50个
            # 分析问题类型
            issue_type = self.analyze_issue_type(product)
            issue_types[issue_type].append(product)
            
            self.stdout.write(f'  第{product["row"]}行: {product["product_name"]}')
            self.stdout.write(f'      货号: {product["product_code"]}')
            self.stdout.write(f'      规格: {product["specification"]}')
            self.stdout.write(f'      价格: {product["price"]}')
            self.stdout.write(f'      库存: {product["stock"]}')
            self.stdout.write(f'      问题: {issue_type}')
            self.stdout.write('')
        
        # 输出问题统计
        self.stdout.write('\n📈 问题类型统计:')
        for issue_type, products in issue_types.items():
            if products:
                self.stdout.write(f'   {issue_type}: {len(products)}')

    def analyze_issue_type(self, product):
        """分析问题类型"""
        product_code = product['product_code']
        product_name = product['product_name']
        specification = product['specification']
        
        # 检查特殊字符
        special_chars = ['/', '\\', '*', '?', '"', '<', '>', '|', ':', ';']
        for char in special_chars:
            if char in product_code or char in product_name or char in specification:
                return 'special_chars'
        
        # 检查长度
        if len(product_code) > 50 or len(product_name) > 255 or len(specification) > 100:
            return 'long_names'
        
        # 检查重复货号
        same_code_count = Product.objects.filter(product_code=product_code).count()
        if same_code_count > 1:
            return 'duplicate_codes'
        
        return 'other'