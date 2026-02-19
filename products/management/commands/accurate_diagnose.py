# sales/management/commands/accurate_diagnose.py
import pandas as pd
from django.core.management.base import BaseCommand
from sales.models import Product

class Command(BaseCommand):
    help = '准确诊断缺失商品问题'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        
        df = pd.read_excel(excel_file)
        
        self.stdout.write(f'📊 Excel总行数: {len(df)}')
        self.stdout.write(f'📦 数据库商品数: {Product.objects.count()}')
        
        # 方法1：基于货号+规格的精确匹配
        self.find_missing_by_exact_match(df)
        
        # 方法2：基于货号的模糊匹配
        self.find_missing_by_code_only(df)

    def find_missing_by_exact_match(self, df):
        """基于货号+规格的精确匹配查找缺失商品"""
        self.stdout.write('\n🔍 方法1: 货号+规格精确匹配')
        
        missing_count = 0
        sample_missing = []
        
        for index, row in df.iterrows():
            product_code = self.get_clean_value(row.get('货号'))
            specification = self.get_clean_value(row.get('规格'))
            product_name = self.get_clean_value(row.get('产品名称'))
            
            if not product_code:
                continue
                
            # 精确匹配
            exists = Product.objects.filter(
                product_code=product_code,
                specification=specification
            ).exists()
            
            if not exists:
                missing_count += 1
                if len(sample_missing) < 10:
                    sample_missing.append({
                        'row': index + 2,
                        'product_code': product_code,
                        'product_name': product_name,
                        'specification': specification
                    })
        
        self.stdout.write(f'   精确匹配缺失: {missing_count}')
        
        if sample_missing:
            self.stdout.write('   缺失商品示例:')
            for item in sample_missing:
                self.stdout.write(f'     第{item["row"]}行: {item["product_name"]}')
                self.stdout.write(f'       货号: {item["product_code"]}')
                self.stdout.write(f'       规格: {item["specification"]}')

    def find_missing_by_code_only(self, df):
        """基于货号的模糊匹配查找缺失商品"""
        self.stdout.write('\n🔍 方法2: 仅货号匹配')
        
        missing_count = 0
        sample_missing = []
        
        for index, row in df.iterrows():
            product_code = self.get_clean_value(row.get('货号'))
            product_name = self.get_clean_value(row.get('产品名称'))
            
            if not product_code:
                continue
                
            # 仅货号匹配
            exists = Product.objects.filter(product_code=product_code).exists()
            
            if not exists:
                missing_count += 1
                if len(sample_missing) < 10:
                    sample_missing.append({
                        'row': index + 2,
                        'product_code': product_code,
                        'product_name': product_name
                    })
        
        self.stdout.write(f'   仅货号匹配缺失: {missing_count}')
        
        if sample_missing:
            self.stdout.write('   缺失商品示例:')
            for item in sample_missing:
                self.stdout.write(f'     第{item["row"]}行: {item["product_name"]}')
                self.stdout.write(f'       货号: {item["product_code"]}')

    def get_clean_value(self, value):
        """清理字段值"""
        if pd.isna(value) or value is None:
            return ''
        return str(value).strip()