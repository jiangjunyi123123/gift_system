# sales/management/commands/diagnose_import_issues.py
import os
import pandas as pd
from django.core.management.base import BaseCommand
from sales.models import Product

class Command(BaseCommand):
    help = '详细诊断导入问题'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        
        df = pd.read_excel(excel_file)
        self.stdout.write(f'📊 Excel总行数: {len(df)}')
        
        # 分析数据问题
        self.analyze_data_issues(df)
        
        # 检查数据库状态
        self.check_database_status()
        
        # 对比分析
        self.compare_excel_database(df)

    def analyze_data_issues(self, df):
        """分析Excel数据问题"""
        self.stdout.write('\n🔍 Excel数据问题分析:')
        
        issues = []
        for index, row in df.iterrows():
            row_num = index + 2
            issue = self.check_row_issue(row, row_num)
            if issue:
                issues.append(issue)
        
        # 分类统计问题
        issue_types = {}
        for issue in issues:
            issue_type = issue['type']
            if issue_type not in issue_types:
                issue_types[issue_type] = []
            issue_types[issue_type].append(issue)
        
        for issue_type, items in issue_types.items():
            self.stdout.write(f'\n❌ {self.get_issue_type_name(issue_type)}: {len(items)}')
            for item in items[:10]:  # 显示前10个
                self.stdout.write(f'   第{item["row"]}行: {item["product_name"]} - {item["message"]}')

    def check_row_issue(self, row, row_num):
        """检查单行数据问题"""
        product_code = row.get('货号')
        product_name = row.get('产品名称')
        
        # 检查货号
        if pd.isna(product_code) or not str(product_code).strip():
            return {
                'type': 'missing_code',
                'row': row_num,
                'product_name': str(product_name) if not pd.isna(product_name) else '未知',
                'message': '货号为空'
            }
        
        # 检查产品名称
        if pd.isna(product_name) or not str(product_name).strip():
            return {
                'type': 'missing_name', 
                'row': row_num,
                'product_name': '未知',
                'message': '产品名称为空'
            }
        
        # 检查价格
        price = row.get('标准售价')
        if pd.isna(price) or not self.is_valid_price(price):
            return {
                'type': 'invalid_price',
                'row': row_num,
                'product_name': str(product_name),
                'message': f'价格无效: {price}'
            }
        
        # 检查是否在数据库中（导入后检查）
        specification = str(row.get('规格', '')).strip()
        exists = Product.objects.filter(
            product_code=str(product_code).strip(),
            specification=specification
        ).exists()
        
        if not exists:
            return {
                'type': 'not_in_db',
                'row': row_num,
                'product_name': str(product_name),
                'message': '导入后仍不在数据库中'
            }
        
        return None

    def check_database_status(self):
        """检查数据库状态"""
        self.stdout.write('\n📦 数据库状态:')
        
        total_products = Product.objects.count()
        self.stdout.write(f'   商品总数: {total_products}')
        
        # 检查重复商品
        from django.db.models import Count
        duplicates = Product.objects.values('product_code', 'specification').annotate(
            count=Count('id')
        ).filter(count__gt=1)
        
        if duplicates.exists():
            self.stdout.write(f'   ⚠️ 发现重复商品: {duplicates.count()} 组')
            for dup in duplicates[:5]:
                self.stdout.write(f'     货号: {dup["product_code"]}, 规格: {dup["specification"]}')

    def compare_excel_database(self, df):
        """对比Excel和数据库"""
        self.stdout.write('\n📊 Excel与数据库对比:')
        
        excel_codes = set()
        for index, row in df.iterrows():
            product_code = row.get('货号')
            specification = str(row.get('规格', '')).strip()
            if not pd.isna(product_code) and str(product_code).strip():
                key = f"{str(product_code).strip()}_{specification}"
                excel_codes.add(key)
        
        db_codes = set()
        for product in Product.objects.all():
            key = f"{product.product_code}_{product.specification}"
            db_codes.add(key)
        
        only_in_excel = excel_codes - db_codes
        only_in_db = db_codes - excel_codes
        
        self.stdout.write(f'   Excel中商品数: {len(excel_codes)}')
        self.stdout.write(f'   数据库中商品数: {len(db_codes)}')
        self.stdout.write(f'   仅在Excel中的商品: {len(only_in_excel)}')
        self.stdout.write(f'   仅在数据库中的商品: {len(only_in_db)}')
        
        if only_in_excel:
            self.stdout.write('\n🔍 仅在Excel中的商品示例:')
            for i, code_key in enumerate(list(only_in_excel)[:10]):
                code, spec = code_key.split('_', 1)
                self.stdout.write(f'   货号: {code}, 规格: {spec}')

    def is_valid_price(self, value):
        """检查价格是否有效"""
        if pd.isna(value):
            return False
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False

    def get_issue_type_name(self, issue_type):
        names = {
            'missing_code': '货号为空',
            'missing_name': '产品名称为空', 
            'invalid_price': '价格无效',
            'not_in_db': '未成功导入'
        }
        return names.get(issue_type, issue_type)