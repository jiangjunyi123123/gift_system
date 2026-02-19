# sales/management/commands/fix_specification_issue.py
import pandas as pd
from django.core.management.base import BaseCommand
from sales.models import Product
from django.db import transaction

class Command(BaseCommand):
    help = '修复规格字段匹配问题'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        
        df = pd.read_excel(excel_file)
        
        self.stdout.write('🔧 开始修复规格字段匹配问题...')
        
        # 分析规格问题
        self.analyze_specification_issues(df)
        
        # 修复匹配问题
        fixed_count = self.fix_matching_issues(df)
        
        self.stdout.write(f'\n🎉 修复完成! 成功修复 {fixed_count} 个商品的规格匹配问题')

    def analyze_specification_issues(self, df):
        """分析规格字段问题"""
        self.stdout.write('\n🔍 分析规格字段问题...')
        
        issue_examples = []
        
        for index, row in df.iterrows():
            if len(issue_examples) >= 10:  # 只分析10个示例
                break
                
            product_code = self.get_clean_value(row.get('货号'))
            excel_spec = self.get_clean_value(row.get('规格'))
            product_name = self.get_clean_value(row.get('产品名称'))
            
            if not product_code:
                continue
            
            # 查找数据库中的商品
            db_products = Product.objects.filter(product_code=product_code)
            
            if db_products.exists():
                db_specs = [p.specification for p in db_products]
                
                # 检查规格是否匹配
                exact_match = any(db_spec == excel_spec for db_spec in db_specs)
                
                if not exact_match:
                    issue_examples.append({
                        'row': index + 2,
                        'product_name': product_name,
                        'product_code': product_code,
                        'excel_spec': excel_spec,
                        'db_specs': db_specs,
                        'match_status': '不匹配'
                    })
        
        if issue_examples:
            self.stdout.write('📋 规格不匹配示例:')
            for example in issue_examples:
                self.stdout.write(f'   第{example["row"]}行: {example["product_name"]}')
                self.stdout.write(f'     货号: {example["product_code"]}')
                self.stdout.write(f'     Excel规格: "{example["excel_spec"]}"')
                self.stdout.write(f'     数据库规格: {example["db_specs"]}')
                self.stdout.write(f'     匹配状态: {example["match_status"]}')

    def fix_matching_issues(self, df):
        """修复匹配问题"""
        self.stdout.write('\n🔧 开始修复匹配问题...')
        
        fixed_count = 0
        
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    product_code = self.get_clean_value(row.get('货号'))
                    excel_spec = self.get_clean_value(row.get('规格'))
                    product_name = self.get_clean_value(row.get('产品名称'))
                    
                    if not product_code:
                        continue
                    
                    # 查找数据库中的商品
                    db_products = Product.objects.filter(product_code=product_code)
                    
                    if db_products.exists():
                        # 检查是否需要更新规格
                        needs_update = self.needs_specification_update(db_products, excel_spec)
                        
                        if needs_update:
                            # 更新第一个商品的规格
                            product_to_update = db_products.first()
                            old_spec = product_to_update.specification
                            product_to_update.specification = excel_spec
                            product_to_update.save()
                            
                            fixed_count += 1
                            self.stdout.write(f'✅ 更新规格: {product_name}')
                            self.stdout.write(f'   货号: {product_code}')
                            self.stdout.write(f'   旧规格: "{old_spec}" -> 新规格: "{excel_spec}"')
                            
                except Exception as e:
                    self.stdout.write(f'❌ 修复失败: {product_name} - {e}')
        
        return fixed_count

    def needs_specification_update(self, db_products, excel_spec):
        """检查是否需要更新规格"""
        # 如果Excel规格为空，不需要更新
        if not excel_spec:
            return False
        
        # 检查是否已经有完全匹配的规格
        exact_match = any(p.specification == excel_spec for p in db_products)
        if exact_match:
            return False
        
        # 检查数据库中的规格是否都为空
        all_empty = all(not p.specification for p in db_products)
        if all_empty:
            return True
        
        # 如果只有一个商品，且规格不匹配，就更新
        if db_products.count() == 1:
            return True
        
        return False

    def get_clean_value(self, value):
        """清理字段值"""
        if pd.isna(value) or value is None:
            return ''
        return str(value).strip()