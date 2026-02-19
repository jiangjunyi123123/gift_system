# sales/management/commands/check_image_import.py
from django.core.management.base import BaseCommand
from sales.models import Product

class Command(BaseCommand):
    help = '检查图片导入结果'

    def handle(self, *args, **options):
        self.stdout.write('🔍 检查图片导入结果...')
        
        # 统计有图片的商品
        products_with_images = Product.objects.filter(description__contains='图片URL:')
        products_with_local_images = Product.objects.exclude(image='')
        
        total_products = Product.objects.count()
        
        self.stdout.write(f'\n📊 图片导入统计:')
        self.stdout.write(f'   商品总数: {total_products}')
        self.stdout.write(f'   有图片URL的商品: {products_with_images.count()}')
        self.stdout.write(f'   有本地图片的商品: {products_with_local_images.count()}')
        
        # 显示一些有图片的商品示例
        self.stdout.write(f'\n🖼️  有图片的商品示例:')
        sample_products = products_with_images[:10]
        for product in sample_products:
            # 从描述中提取图片URL
            image_url = None
            if product.description and '图片URL:' in product.description:
                lines = product.description.split('\n')
                for line in lines:
                    if line.startswith('图片URL:'):
                        image_url = line.replace('图片URL:', '').strip()
                        break
            
            self.stdout.write(f'   📦 {product.name} ({product.product_code})')
            self.stdout.write(f'      图片URL: {image_url[:80]}{"..." if len(image_url) > 80 else ""}')