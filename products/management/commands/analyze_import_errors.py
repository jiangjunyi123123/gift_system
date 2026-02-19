# sales/management/commands/analyze_import_errors.py
import os
import pandas as pd
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = '分析导入错误的原因'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')
        parser.add_argument(
            '--sheet-name',
            type=str,
            default=0,
            help='工作表名称'
        )

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        sheet_name = options['sheet_name']
        
        if not os.path.exists(excel_file):
            self.stdout.write(self.style.ERROR(f'❌ 文件不存在: {excel_file}'))
            return

        try:
            # 读取Excel文件
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            self.stdout.write(f'📊 总行数: {len(df)}')
            
            # 分析数据质量问题
            self.analyze_data_quality(df)
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ 读取文件失败: {e}'))

    def analyze_data_quality(self, df):
        """分析数据质量问题"""
        
        self.stdout.write('\n🔍 数据质量分析:')
        
        # 1. 检查必要字段
        required_fields = ['货号', '产品名称']
        for field in required_fields:
            if field in df.columns:
                empty_count = df[field].isna().sum()
                self.stdout.write(f'   {field}: {empty_count} 个空值')
            else:
                self.stdout.write(f'   ⚠️ 缺少字段: {field}')
        
        # 2. 检查价格字段
        price_columns = ['标准售价', '售价', '价格']
        for col in price_columns:
            if col in df.columns:
                invalid_prices = df[df[col].apply(lambda x: not self.is_valid_price(x))]
                self.stdout.write(f'   {col}: {len(invalid_prices)} 个无效价格')
        
        # 3. 检查库存字段
        stock_columns = ['库存数', '库存数量', '库存']
        for col in stock_columns:
            if col in df.columns:
                invalid_stocks = df[df[col].apply(lambda x: not self.is_valid_stock(x))]
                self.stdout.write(f'   {col}: {len(invalid_stocks)} 个无效库存')
        
        # 4. 显示前几个有问题的行
        self.stdout.write('\n📋 问题数据示例:')
        problem_samples = 0
        for index, row in df.iterrows():
            if problem_samples >= 5:  # 只显示前5个问题
                break
                
            issues = self.check_row_issues(row)
            if issues:
                self.stdout.write(f'   第{index+2}行: {issues}')
                problem_samples += 1

    def is_valid_price(self, value):
        """检查价格是否有效"""
        if pd.isna(value):
            return False
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False

    def is_valid_stock(self, value):
        """检查库存是否有效"""
        if pd.isna(value):
            return False
        try:
            int(float(value))  # 处理可能是浮点数的库存
            return True
        except (ValueError, TypeError):
            return False

    def check_row_issues(self, row):
        """检查单行数据的问题"""
        issues = []
        
        # 检查货号
        product_code = self.get_value(row, ['货号', '商品编码', '编码'])
        if not product_code or pd.isna(product_code):
            issues.append('货号为空')
        
        # 检查产品名称
        product_name = self.get_value(row, ['产品名称', '商品名称', '名称'])
        if not product_name or pd.isna(product_name):
            issues.append('产品名称为空')
        
        # 检查价格
        price = self.get_value(row, ['标准售价', '售价', '价格'])
        if not self.is_valid_price(price):
            issues.append('价格无效')
        
        # 检查库存
        stock = self.get_value(row, ['库存数', '库存数量', '库存'])
        if not self.is_valid_stock(stock):
            issues.append('库存无效')
        
        return ', '.join(issues) if issues else None

    def get_value(self, row, possible_keys):
        """从行数据中获取值"""
        for key in possible_keys:
            if key in row and not pd.isna(row[key]):
                return row[key]
        return None