# sales/management/commands/fix_nan_specifications.py
from django.core.management.base import BaseCommand
from sales.models import Product
from django.db import transaction

class Command(BaseCommand):
    help = '修复规格字段中的 "nan" 字符串问题'

    def handle(self, *args, **options):
        self.stdout.write('🔧 修复规格字段中的 "nan" 字符串问题...')
        
        # 查找所有规格为 "nan" 的商品
        nan_products = Product.objects.filter(specification='nan')
        
        self.stdout.write(f'📋 找到 {nan_products.count()} 个规格为 "nan" 的商品')
        
        # 修复这些商品
        fixed_count = 0
        
        with transaction.atomic():
            for product in nan_products:
                product.specification = ''  # 改为空字符串
                product.save()
                fixed_count += 1
                
                if fixed_count % 100 == 0:
                    self.stdout.write(f'⏳ 已修复 {fixed_count} 个商品...')
        
        self.stdout.write(f'✅ 成功修复 {fixed_count} 个商品的规格字段')
        
        # 验证修复结果
        remaining_nan = Product.objects.filter(specification='nan').count()
        empty_specs = Product.objects.filter(specification='').count()
        
        self.stdout.write(f'\n📊 修复后统计:')
        self.stdout.write(f'   仍为 "nan" 的商品: {remaining_nan}')
        self.stdout.write(f'   空规格的商品: {empty_specs}')