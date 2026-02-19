# sales/management/commands/import_product_images.py
import pandas as pd
from django.core.management.base import BaseCommand
from sales.models import Product
import requests
from django.core.files.base import ContentFile
import os
from urllib.parse import urlparse
import time

class Command(BaseCommand):
    help = '通过货号匹配导入商品图片'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='包含图片URL的Excel文件路径')
        parser.add_argument(
            '--download',
            action='store_true',
            help='是否下载图片到本地服务器',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='模拟运行，不实际下载图片',
        )

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        download_images = options['download']
        dry_run = options['dry_run']
        
        if not os.path.exists(excel_file):
            self.stdout.write(self.style.ERROR(f'❌ 文件不存在: {excel_file}'))
            return

        try:
            df = pd.read_excel(excel_file)
            self.stdout.write(f'📊 读取到 {len(df)} 行图片数据')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ 读取Excel文件失败: {e}'))
            return

        # 处理图片数据
        processed_count = 0
        matched_count = 0
        error_count = 0

        for index, row in df.iterrows():
            try:
                row_num = index + 2
                product_code = str(row.get('货号', '')).strip()
                product_name = str(row.get('产品名称', '')).strip()
                image_url = str(row.get('图片', '')).strip()

                if not product_code:
                    self.stdout.write(f'⚠️ 第{row_num}行跳过: 货号为空')
                    continue

                if not image_url or image_url.lower() in ['', 'nan', 'null']:
                    self.stdout.write(f'⚠️ 第{row_num}行跳过: 图片URL为空')
                    continue

                # 查找匹配的商品
                matched_products = Product.objects.filter(product_code=product_code)
                
                if not matched_products.exists():
                    self.stdout.write(f'❌ 第{row_num}行: 货号 {product_code} 未找到匹配商品')
                    error_count += 1
                    continue

                matched_count += 1
                self.stdout.write(f'✅ 第{row_num}行: 找到 {matched_products.count()} 个匹配商品')

                # 为每个匹配的商品处理图片
                for product in matched_products:
                    if dry_run:
                        self.stdout.write(f'   🧪 模拟: {product.name} -> {image_url}')
                    else:
                        success = self.process_product_image(product, image_url, download_images)
                        if success:
                            processed_count += 1
                        else:
                            error_count += 1

            except Exception as e:
                error_count += 1
                self.stdout.write(f'💥 第{row_num}行处理失败: {e}')

        # 输出结果
        self.stdout.write(f'\n📈 导入统计:')
        self.stdout.write(f'   总行数: {len(df)}')
        self.stdout.write(f'   匹配商品数: {matched_count}')
        self.stdout.write(f'   处理图片数: {processed_count}')
        self.stdout.write(f'   错误数量: {error_count}')

        if dry_run:
            self.stdout.write(self.style.WARNING('🧪 模拟运行完成 - 未实际处理图片'))
        else:
            self.stdout.write(self.style.SUCCESS('🎉 图片导入完成!'))

    def process_product_image(self, product, image_url, download_images):
        """处理商品图片"""
        try:
            if download_images:
                # 下载图片到本地
                return self.download_and_save_image(product, image_url)
            else:
                # 只保存图片URL到描述或备注字段
                return self.save_image_url(product, image_url)
                
        except Exception as e:
            self.stdout.write(f'   ❌ 处理图片失败 {product.name}: {e}')
            return False

    def download_and_save_image(self, product, image_url):
        """下载并保存图片到本地"""
        try:
            # 下载图片
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            
            # 获取文件扩展名
            parsed_url = urlparse(image_url)
            file_extension = os.path.splitext(parsed_url.path)[1] or '.jpg'
            
            # 生成文件名
            filename = f"{product.product_code}_{product.id}{file_extension}"
            
            # 保存图片
            product.image.save(filename, ContentFile(response.content), save=True)
            
            self.stdout.write(f'   ✅ 下载图片: {product.name} -> {filename}')
            return True
            
        except Exception as e:
            self.stdout.write(f'   ❌ 下载失败 {product.name}: {e}')
            return False

    def save_image_url(self, product, image_url):
        """保存图片URL到商品描述字段"""
        try:
            # 在描述中添加图片URL（如果描述不为空）
            if product.description:
                if '图片URL:' not in product.description:
                    product.description += f'\n图片URL: {image_url}'
            else:
                product.description = f'图片URL: {image_url}'
            
            product.save()
            self.stdout.write(f'   ✅ 保存URL: {product.name}')
            return True
            
        except Exception as e:
            self.stdout.write(f'   ❌ 保存URL失败 {product.name}: {e}')
            return False