# sales/management/commands/batch_fix_specifications.py
from django.core.management.base import BaseCommand
from sales.models import Product
from django.db import transaction

class Command(BaseCommand):
    help = '批量修复规格字段'

    def handle(self, *args, **options):
        self.stdout.write('🔧 批量修复规格字段...')
        
        # 将 None 规格转为空字符串
        updated_count = Product.objects.filter(specification__isnull=True).update(specification='')
        self.stdout.write(f'✅ 将 {updated_count} 个 None 规格转为空字符串')
        
        # 修剪规格字段的空格
        products = Product.objects.all()
        trimmed_count = 0
        
        with transaction.atomic():
            for product in products:
                original_spec = product.specification
                cleaned_spec = original_spec.strip() if original_spec else ''
                
                if original_spec != cleaned_spec:
                    product.specification = cleaned_spec
                    product.save()
                    trimmed_count += 1
        
        self.stdout.write(f'✅ 修剪了 {trimmed_count} 个规格字段的空格')
        
        # 最终统计
        total_products = Product.objects.count()
        empty_specs = Product.objects.filter(specification='').count()
        
        self.stdout.write(f'\n📊 最终统计:')
        self.stdout.write(f'   商品总数: {total_products}')
        self.stdout.write(f'   空规格商品: {empty_specs}')