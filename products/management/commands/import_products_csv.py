import os
import pandas as pd
from django.core.management.base import BaseCommand
from categories.models import Category
from products.models import Product


class Command(BaseCommand):
    help = 'Import products from CSV file'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='CSV file path')
        parser.add_argument('--dry-run', action='store_true', help='Do not save data')

    def handle(self, *args, **options):
        file_path = options['file_path']
        dry_run = options['dry_run']

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return

        try:
            df = pd.read_csv(file_path)
        except Exception as exc:
            self.stdout.write(self.style.ERROR(f'Failed to read CSV: {exc}'))
            return

        self.stdout.write(f'Loaded {len(df)} rows')
        self.stdout.write(f'Columns: {list(df.columns)}')

        imported_count = 0
        updated_count = 0
        skipped_count = 0
        error_count = 0

        for index, row in df.iterrows():
            try:
                product_code = self._get_value(row, ['货号', '商品编码', '编码', 'ProductCode'])
                if not product_code:
                    skipped_count += 1
                    continue

                product_code = str(product_code).strip()
                name = self._get_value(row, ['产品名称', '商品名称', '名称', 'ProductName'])
                name = str(name).strip() if name else ''
                if not name:
                    skipped_count += 1
                    continue

                category_name = self._get_value(row, ['类别', '产品小类', '分类', 'Category'])
                category_name = str(category_name).strip() if category_name else '未分类'
                category, _ = Category.objects.get_or_create(name=category_name)

                specification = self._get_value(row, ['规格', '规格说明', 'Specification'])
                specification = str(specification).strip() if specification else ''

                unit = self._get_value(row, ['单位', '计量单位', 'Unit'])
                unit = str(unit).strip() if unit else ''

                brand = self._get_value(row, ['品牌', 'Brand'])
                brand = str(brand).strip() if brand else ''

                price = self._to_float(self._get_value(row, ['标准售价', '售价', '价格', 'Price']))
                stock = self._to_int(self._get_value(row, ['库存数', '库存数量', '库存', 'Stock']))
                description = self._get_value(row, ['描述', '商品描述', 'Description'])
                description = str(description).strip() if description else ''
                notes = self._get_value(row, ['备注', '说明', 'Notes'])
                notes = str(notes).strip() if notes else ''

                existing = Product.objects.filter(
                    product_code=product_code,
                    specification=specification
                ).first()

                if existing:
                    if not dry_run:
                        existing.name = name
                        existing.category = category
                        existing.unit = unit
                        existing.brand = brand
                        existing.price = price
                        existing.stock_quantity = stock
                        existing.description = description
                        existing.notes = notes
                        existing.save()
                    updated_count += 1
                else:
                    if not dry_run:
                        Product.objects.create(
                            product_code=product_code,
                            name=name,
                            specification=specification,
                            unit=unit,
                            price=price,
                            stock_quantity=stock,
                            category=category,
                            brand=brand,
                            description=description,
                            notes=notes,
                            is_active=True
                        )
                    imported_count += 1
            except Exception as exc:
                error_count += 1
                self.stdout.write(self.style.ERROR(
                    f'Row {index + 2} failed: {exc}'
                ))

        self.stdout.write(
            self.style.SUCCESS(
                f'Done. Imported: {imported_count}, '
                f'Updated: {updated_count}, '
                f'Skipped: {skipped_count}, '
                f'Errors: {error_count}'
            )
        )

    @staticmethod
    def _get_value(row, keys):
        for key in keys:
            if key in row and pd.notna(row[key]):
                return row[key]
        return None

    @staticmethod
    def _to_float(value):
        try:
            return float(value) if value not in (None, '') else 0.0
        except (ValueError, TypeError):
            return 0.0

    @staticmethod
    def _to_int(value):
        try:
            return int(value) if value not in (None, '') else 0
        except (ValueError, TypeError):
            return 0

