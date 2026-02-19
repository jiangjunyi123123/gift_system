# sales/management/commands/deep_debug_specification.py
import pandas as pd
from django.core.management.base import BaseCommand
from sales.models import Product

class Command(BaseCommand):
    help = '深度调试规格字段匹配问题'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        
        df = pd.read_excel(excel_file)
        
        self.stdout.write('🔍 深度调试规格字段匹配问题...')
        
        # 详细分析前20个不匹配的案例
        self.deep_analyze_mismatches(df)

    def deep_analyze_mismatches(self, df):
        """深度分析不匹配案例"""
        analyzed_count = 0
        
        for index, row in df.iterrows():
            if analyzed_count >= 20:  # 只分析前20个
                break
                
            product_code = self.get_clean_value(row.get('货号'))
            excel_spec = self.get_clean_value(row.get('规格'))
            product_name = self.get_clean_value(row.get('产品名称'))
            
            if not product_code:
                continue
            
            # 查找数据库中的商品
            db_products = Product.objects.filter(product_code=product_code)
            
            if db_products.exists():
                # 检查精确匹配
                exact_match = any(p.specification == excel_spec for p in db_products)
                
                if not exact_match:
                    analyzed_count += 1
                    self.analyze_single_mismatch(
                        row_num=index + 2,
                        product_name=product_name,
                        product_code=product_code,
                        excel_spec=excel_spec,
                        db_products=db_products
                    )

    def analyze_single_mismatch(self, row_num, product_name, product_code, excel_spec, db_products):
        """分析单个不匹配案例"""
        self.stdout.write(f'\n🔍 第{row_num}行分析: {product_name}')
        self.stdout.write(f'   货号: {product_code}')
        self.stdout.write(f'   Excel规格: "{excel_spec}" (长度: {len(excel_spec)}, 类型: {type(excel_spec)})')
        
        # 详细检查数据库中的每个商品
        for i, product in enumerate(db_products):
            db_spec = product.specification
            self.stdout.write(f'   数据库商品{i+1}:')
            self.stdout.write(f'     ID: {product.id}')
            self.stdout.write(f'     规格: "{db_spec}" (长度: {len(db_spec)}, 类型: {type(db_spec)})')
            self.stdout.write(f'     名称: {product.name}')
            self.stdout.write(f'     价格: {product.price}')
            self.stdout.write(f'     创建时间: {product.created_at}')
            
            # 检查是否相等
            is_equal = db_spec == excel_spec
            self.stdout.write(f'     是否相等: {is_equal}')
            
            # 如果是空字符串，检查具体内容
            if db_spec == '' and excel_spec == '':
                self.stdout.write(f'     🚨 都是空字符串但不相等！')
                self.stdout.write(f'     db_spec repr: {repr(db_spec)}')
                self.stdout.write(f'     excel_spec repr: {repr(excel_spec)}')
        
        # 检查是否有重复商品
        if db_products.count() > 1:
            self.stdout.write(f'   ⚠️ 发现 {db_products.count()} 个相同货号的商品')

    def get_clean_value(self, value):
        """清理字段值"""
        if pd.isna(value) or value is None:
            return ''
        return str(value).strip()