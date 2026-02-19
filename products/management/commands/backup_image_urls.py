# sales/management/commands/backup_image_urls.py
import pandas as pd
from django.core.management.base import BaseCommand
from sales.models import Product
from django.utils import timezone

class Command(BaseCommand):
    help = '备份所有商品的图片URL'

    def add_arguments(self, parser):
        parser.add_argument('output_file', type=str, help='输出文件路径')

    def handle(self, *args, **options):
        output_file = options['output_file']
        
        products = Product.objects.all()
        
        # 创建备份数据
        backup_data = []
        for product in products:
            # 从描述中提取图片URL
            image_url = None
            if product.description and '图片URL:' in product.description:
                # 提取图片URL
                lines = product.description.split('\n')
                for line in lines:
                    if line.startswith('图片URL:'):
                        image_url = line.replace('图片URL:', '').strip()
                        break
            
            backup_data.append({
                '货号': product.product_code,
                '产品名称': product.name,
                '规格': product.specification,
                '图片URL': image_url or '',
                '商品ID': product.id
            })
        
        # 保存到Excel
        df = pd.DataFrame(backup_data)
        df.to_excel(output_file, index=False)
        
        self.stdout.write(self.style.SUCCESS(
            f'✅ 已备份 {len(backup_data)} 个商品的图片URL到: {output_file}'
        ))