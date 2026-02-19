import os
import re
import time
from urllib.parse import urlparse

import pandas as pd
import requests
from django.core.files import File
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.conf import settings

from products.models import Product


class Command(BaseCommand):
    help = 'Import product images from CSV file'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='CSV file path')
        parser.add_argument(
            '--images-dir',
            type=str,
            default='',
            help='Local images directory (optional)'
        )
        parser.add_argument(
            '--download',
            action='store_true',
            help='Download images when local file not found'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Do not save data'
        )

    @staticmethod
    def _resolve_csv_in_project_root(given_path):
        """当给定路径不存在时，在项目根目录按文件名中的数字匹配 CSV。用于避免控制台编码导致找不到文件。"""
        base_dir = getattr(settings, 'BASE_DIR', None)
        if not base_dir or not os.path.isdir(base_dir):
            return None
        digits = re.findall(r'\d+', os.path.basename(given_path))
        if not digits:
            return None
        candidates = []
        for name in os.listdir(base_dir):
            if not name.endswith('.csv'):
                continue
            if any(d in name for d in digits):
                candidates.append(os.path.join(base_dir, name))
        if len(candidates) == 1:
            return candidates[0]
        if len(candidates) > 1:
            # 优先匹配数字段最长的（如 202602131556）
            best = max(digits, key=len)
            for p in candidates:
                if best in os.path.basename(p):
                    return p
            return candidates[0]
        return None

    def handle(self, *args, **options):
        file_path = options['file_path']
        images_dir = options['images_dir']
        download = options['download']
        dry_run = options['dry_run']

        if not os.path.exists(file_path):
            resolved = self._resolve_csv_in_project_root(file_path)
            if resolved:
                file_path = resolved
                self.stdout.write(f'Resolved CSV: {file_path}')
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return

        try:
            df = pd.read_csv(file_path, encoding='utf-8-sig')
        except Exception as exc:
            self.stdout.write(self.style.ERROR(f'Failed to read CSV: {exc}'))
            return

        matched = 0
        processed = 0
        errors = 0
        skipped = 0

        for index, row in df.iterrows():
            try:
                product_code = self._get_value(row, ['货号', '商品编码', '编码', 'ProductCode'])
                product_name = self._get_value(row, ['产品名称', '产品名', '名称', 'Name'])
                image_url = self._get_value(row, ['图片', '图片URL', 'Image', 'ImageUrl'])

                if not image_url or (not product_code and not product_name):
                    skipped += 1
                    continue

                image_url = str(image_url).strip()
                if not image_url or image_url.lower() in ('nan', 'null', ''):
                    skipped += 1
                    continue

                product_code = self._str_clean(product_code)
                product_name = self._str_clean(product_name)
                products = Product.objects.none()
                if product_code:
                    products = Product.objects.filter(product_code=product_code)
                if not products.exists() and product_name:
                    products = Product.objects.filter(name=product_name)
                if not products.exists() and product_name:
                    products = Product.objects.filter(name__icontains=product_name)

                if not products.exists():
                    errors += 1
                    continue

                matched += products.count()

                local_path = self._find_local_image(image_url, images_dir)
                for product in products:
                    if dry_run:
                        self.stdout.write(f'[DRY] {product.product_code} -> {image_url}')
                        processed += 1
                        continue
                    if local_path:
                        self._save_local_image(product, local_path)
                        self.stdout.write(f'[LOCAL] {product.product_code} -> {os.path.basename(local_path)}')
                        processed += 1
                    elif download:
                        if self._download_image(product, image_url):
                            self.stdout.write(f'[DL] {product.product_code} -> {image_url}')
                            processed += 1
                        time.sleep(0.1)
                    else:
                        skipped += 1
                if (index + 1) % 50 == 0:
                    self.stdout.write(
                        f'Progress {index + 1}/{len(df)} '
                        f'processed={processed} skipped={skipped} errors={errors}'
                    )
            except Exception as exc:
                errors += 1
                self.stdout.write(self.style.ERROR(
                    f'Row {index + 2} failed: {exc}'
                ))

        self.stdout.write(
            self.style.SUCCESS(
                f'Done. Matched: {matched}, '
                f'Processed: {processed}, '
                f'Skipped: {skipped}, '
                f'Errors: {errors}'
            )
        )

    @staticmethod
    def _get_value(row, keys):
        for key in keys:
            if key in row and pd.notna(row[key]):
                return row[key]
        return None

    @staticmethod
    def _str_clean(val):
        if val is None or (isinstance(val, float) and pd.isna(val)):
            return ''
        s = str(val).strip()
        return '' if s.lower() in ('nan', 'null') else s

    @staticmethod
    def _find_local_image(image_url, images_dir):
        if not images_dir:
            return ''
        if not os.path.isdir(images_dir):
            return ''
        parsed = urlparse(image_url)
        filename = os.path.basename(parsed.path)
        if not filename:
            return ''
        candidate = os.path.join(images_dir, filename)
        return candidate if os.path.exists(candidate) else ''

    @staticmethod
    def _save_local_image(product, file_path):
        filename = os.path.basename(file_path)
        with open(file_path, 'rb') as handle:
            product.image.save(filename, File(handle), save=True)

    def _download_image(self, product, image_url):
        try:
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            parsed = urlparse(image_url)
            ext = os.path.splitext(parsed.path)[1] or '.jpg'
            filename = f'{product.product_code}_{product.id}{ext}'
            product.image.save(filename, ContentFile(response.content), save=True)
            return True
        except Exception as exc:
            self.stdout.write(self.style.ERROR(f'Download failed: {exc}'))
            return False

