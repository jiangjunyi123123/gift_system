import csv
import os
from urllib.parse import urlparse

from django.core.management.base import BaseCommand

from products.models import Product


class Command(BaseCommand):
    help = 'Export missing image list from image CSV'

    def add_arguments(self, parser):
        parser.add_argument('images_csv', type=str, help='Images CSV path')
        parser.add_argument(
            '--output',
            type=str,
            default='',
            help='Output CSV path'
        )
        parser.add_argument(
            '--images-dir',
            type=str,
            default='',
            help='Local images directory to check by filename'
        )

    def handle(self, *args, **options):
        images_csv = options['images_csv']
        output_path = options['output']
        images_dir = options['images_dir']

        if not os.path.exists(images_csv):
            self.stdout.write(self.style.ERROR(f'File not found: {images_csv}'))
            return

        if not output_path:
            output_path = os.path.join(os.getcwd(), 'missing_images.csv')

        missing_rows = []
        seen = set()

        with open(images_csv, 'r', encoding='utf-8-sig', newline='') as handle:
            reader = csv.reader(handle)
            header = next(reader, [])
            if len(header) < 3:
                self.stdout.write(self.style.ERROR('Invalid CSV header'))
                return

            for row in reader:
                if len(row) < 3:
                    continue
                product_code = row[0].strip()
                product_name = row[1].strip()
                image_url = row[2].strip()
                if not product_code or not image_url:
                    continue

                key = (product_code, image_url)
                if key in seen:
                    continue
                seen.add(key)

                products = Product.objects.filter(product_code=product_code)
                if not products.exists():
                    missing_rows.append({
                        'product_code': product_code,
                        'product_name': product_name,
                        'image_url': image_url,
                        'reason': 'product_not_found'
                    })
                    continue

                has_image = products.exclude(image='').exclude(image__isnull=True).exists()
                if has_image:
                    continue

                local_hint = ''
                if images_dir:
                    parsed = urlparse(image_url)
                    filename = os.path.basename(parsed.path)
                    if filename:
                        local_path = os.path.join(images_dir, filename)
                        if os.path.exists(local_path):
                            local_hint = 'local_file_exists'

                missing_rows.append({
                    'product_code': product_code,
                    'product_name': product_name,
                    'image_url': image_url,
                    'reason': local_hint or 'image_missing'
                })

        with open(output_path, 'w', encoding='utf-8', newline='') as output:
            writer = csv.DictWriter(
                output,
                fieldnames=['product_code', 'product_name', 'image_url', 'reason']
            )
            writer.writeheader()
            writer.writerows(missing_rows)

        self.stdout.write(
            self.style.SUCCESS(
                f'Exported {len(missing_rows)} rows to {output_path}'
            )
        )

