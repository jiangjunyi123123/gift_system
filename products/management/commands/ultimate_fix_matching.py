# sales/management/commands/ultimate_fix_matching.py
import pandas as pd
from django.core.management.base import BaseCommand
from sales.models import Product
from django.db import transaction

class Command(BaseCommand):
    help = '终极修复匹配问题'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')
        parser.add_argument(
            '--fix-duplicates',
            action='store_true',
            help='修复重复商品',
        )

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        fix_duplicates = options['fix_duplicates']
        
        df = pd.read_excel(excel_file)
        
        self.stdout.write('🚀 开始终极修复匹配问题...')
        
        if fix_duplicates:
            self.fix_duplicate_products()
        
        # 重新匹配所有商品
        matched_count = self.rematch_all_products(df)
        
        self.stdout.write(f'\n🎉 修复完成! 成功匹配 {matched_count} 个商品')

    def fix_duplicate_products(self):
        """修复重复商品"""
        self.stdout.write('🔧 修复重复商品...')
        
        from django.db.models import Count
        duplicates = Product.objects.values('product_code', 'specification').annotate(
            count=Count('id')
        ).filter(count__gt=1)
        
        for dup in duplicates:
            duplicate_products = Product.objects.filter(
                product_code=dup['product_code'],
                specification=dup['specification']
            )
            
            # 保留最新的，删除其他的
            keep_product = duplicate_products.latest('created_at')
            delete_count = duplicate_products.exclude(id=keep_product.id).count()
            
            duplicate_products.exclude(id=keep_product.id).delete()
            
            self.stdout.write(f'   修复: {dup["product_code"]} - 保留1个，删除{delete_count}个')

    def rematch_all_products(self, df):
        """重新匹配所有商品"""
        self.stdout.write('\n🔧 重新匹配所有商品...')
        
        matched_count = 0
        total_rows = len(df)
        
        with transaction.atomic():
            for index, row in df.iterrows():
                product_code = self.get_clean_value(row.get('货号'))
                excel_spec = self.get_clean_value(row.get('规格'))
                product_name = self.get_clean_value(row.get('产品名称'))
                
                if not product_code:
                    continue
                
                # 查找数据库中的商品
                db_products = Product.objects.filter(product_code=product_code)
                
                if db_products.exists():
                    # 强制匹配第一个商品（不管规格）
                    product = db_products.first()
                    
                    # 更新商品信息
                    product.name = product_name
                    product.specification = excel_spec  # 强制使用Excel的规格
                    product.price = self.safe_float(row.get('标准售价'), 0.0)
                    product.stock_quantity = self.safe_int(row.get('库存数'), 0)
                    product.save()
                    
                    matched_count += 1
                    
                    if matched_count % 100 == 0:
                        self.stdout.write(f'⏳ 已匹配 {matched_count}/{total_rows}...')
        
        return matched_count

    def safe_float(self, value, default=0.0):
        """安全转换为浮点数"""
        try:
            if isinstance(value, str):
                value = value.replace(',', '')
            return float(value) if not pd.isna(value) else default
        except:
            return default

    def safe_int(self, value, default=0):
        """安全转换为整数"""
        try:
            return int(float(value)) if not pd.isna(value) else default
        except:
            return default

    def get_clean_value(self, value):
        """清理字段值"""
        if pd.isna(value) or value is None:
            return ''
        return str(value).strip()