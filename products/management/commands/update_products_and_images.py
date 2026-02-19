# products/management/commands/update_products_and_images.py
"""
从第三方导出的产品数据和图片目录，更新本系统商品及图片。
用法:
  python manage.py update_products_and_images "产品数据目录或文件" "图片目录"
  python manage.py update_products_and_images "..." "..." --dry-run
"""
import os
import re
from pathlib import Path

import pandas as pd
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.conf import settings

from categories.models import Category
from products.models import Product


# 支持的表格扩展名
DATA_EXTENSIONS = ('.xlsx', '.xls', '.csv')
# 支持的图片扩展名
IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp')


def _get_value(row, keys, default=''):
    for k in keys:
        if k in row and pd.notna(row.get(k)):
            v = row[k]
            return v if v is None else str(v).strip()
    return default


def _to_float(val):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return 0.0
    try:
        if isinstance(val, str):
            val = val.replace(',', '').strip()
        return float(val)
    except (ValueError, TypeError):
        return 0.0


def _to_int(val):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return 0
    try:
        if isinstance(val, str):
            val = val.replace(',', '').strip()
        return int(float(val))
    except (ValueError, TypeError):
        return 0


def find_data_file(folder_path):
    """在目录中查找第一个 Excel 或 CSV 文件"""
    folder = Path(folder_path)
    if not folder.is_dir():
        return None
    for ext in DATA_EXTENSIONS:
        for f in folder.glob(f'*{ext}'):
            return str(f)
    return None


def load_data_frame(path):
    """根据扩展名用 pandas 读取"""
    path = Path(path)
    if not path.exists():
        return None
    suf = path.suffix.lower()
    try:
        if suf == '.csv':
            return pd.read_csv(path, encoding='utf-8-sig')
        if suf in ('.xlsx', '.xls'):
            return pd.read_excel(path)
    except Exception:
        try:
            if suf == '.csv':
                return pd.read_csv(path, encoding='gbk')
        except Exception:
            pass
    return None


def get_category(category_name):
    if not category_name or (isinstance(category_name, float) and pd.isna(category_name)):
        category_name = '未分类'
    category_name = str(category_name).strip() or '未分类'
    cat, _ = Category.objects.get_or_create(name=category_name, defaults={'level': 1})
    return cat


def product_code_from_image_name(filename):
    """
    从图片文件名推断货号。
    常见: 货号.jpg, 货号_xxx.jpg, 货号_1.jpg
    返回 (货号, 是否精确匹配)
    """
    base = Path(filename).stem
    if not base:
        return None, False
    # 精确: 整个文件名为货号
    if re.match(r'^[A-Za-z0-9\-_]+$', base) and '_' not in base:
        return base, True
    # 取第一段作为货号 (货号_其他)
    parts = base.split('_')
    if parts:
        code = parts[0].strip()
        if code:
            return code, False
    return base, False


class Command(BaseCommand):
    help = '从产品数据目录和图片目录更新商品及图片（第三方迁移用）'

    def add_arguments(self, parser):
        parser.add_argument(
            'product_data_path',
            type=str,
            help='产品数据目录或单个 Excel/CSV 文件路径',
        )
        parser.add_argument(
            'image_folder_path',
            type=str,
            help='图片所在目录路径（使用 --images-only 时仍必填）',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='仅预览，不写入数据库和文件',
        )
        parser.add_argument(
            '--update-only',
            action='store_true',
            help='只更新商品数据，不处理图片',
        )
        parser.add_argument(
            '--images-only',
            action='store_true',
            help='只根据图片目录更新图片，不读产品表',
        )

    def handle(self, *args, **options):
        product_path = options['product_data_path'].strip().strip('"')
        image_path = options['image_folder_path'].strip().strip('"')
        dry_run = options['dry_run']
        update_only = options['update_only']
        images_only = options['images_only']

        if dry_run:
            self.stdout.write(self.style.WARNING('【模拟运行】不会写入数据库和文件'))

        stats = {'imported': 0, 'updated': 0, 'skipped': 0, 'errors': 0, 'images_linked': 0}

        if not images_only:
            data_file = product_path
            if os.path.isdir(product_path):
                data_file = find_data_file(product_path)
                if not data_file:
                    self.stdout.write(self.style.ERROR(
                        f'未在目录中找到 Excel/CSV 文件: {product_path}'
                    ))
                    return
            if not os.path.isfile(data_file):
                self.stdout.write(self.style.ERROR(f'文件不存在: {data_file}'))
                return

            df = load_data_frame(data_file)
            if df is None or df.empty:
                self.stdout.write(self.style.ERROR(f'无法读取或表格为空: {data_file}'))
                return

            self.stdout.write(f'已读取: {data_file}，共 {len(df)} 行')
            self.stdout.write(f'列名: {list(df.columns)}')
            self._update_products(df, dry_run, stats)

        if not update_only and os.path.isdir(image_path):
            self._link_images(image_path, dry_run, stats)
        elif not update_only:
            self.stdout.write(self.style.WARNING(f'图片目录不存在或不是目录: {image_path}'))

        self.stdout.write(self.style.SUCCESS(
            f'\n完成: 新增 {stats["imported"]}, 更新 {stats["updated"]}, '
            f'跳过 {stats["skipped"]}, 错误 {stats["errors"]}, 关联图片 {stats["images_linked"]}'
        ))

    def _update_products(self, df, dry_run, stats):
        for index, row in df.iterrows():
            try:
                product_code = _get_value(row, ['货号', '商品编码', '编码', 'ProductCode'])
                if not product_code:
                    stats['skipped'] += 1
                    continue

                name = _get_value(row, ['产品名称', '商品名称', '名称', 'ProductName'])
                if not name:
                    name = f'未命名_{product_code}'

                specification = _get_value(row, ['规格', '规格说明', 'Specification']) or ''
                category_name = _get_value(row, ['类别', '产品小类', '分类', 'Category'])
                category = get_category(category_name)

                unit = _get_value(row, ['单位', '计量单位', 'Unit']) or ''
                brand = _get_value(row, ['品牌', 'Brand']) or ''
                price = _to_float(_get_value(row, ['标准售价', '售价', '价格', 'Price']))
                stock = _to_int(_get_value(row, ['库存数', '库存数量', '库存', 'Stock']))
                description = _get_value(row, ['描述', '商品描述', 'Description']) or ''
                notes = _get_value(row, ['备注', '说明', 'Notes']) or ''
                storage_location = _get_value(row, ['库位', '存储位置', 'StorageLocation']) or ''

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
                        existing.storage_location = storage_location
                        existing.save()
                    stats['updated'] += 1
                    if (index + 1) % 100 == 0:
                        self.stdout.write(f'  已处理 {index + 1}/{len(df)} 行')
                else:
                    if not dry_run:
                        Product.objects.create(
                            product_code=product_code,
                            name=name,
                            specification=specification,
                            category=category,
                            unit=unit,
                            brand=brand,
                            price=price,
                            stock_quantity=stock,
                            description=description,
                            notes=notes,
                            storage_location=storage_location,
                            is_active=True,
                        )
                    stats['imported'] += 1
                    if (index + 1) % 100 == 0:
                        self.stdout.write(f'  已处理 {index + 1}/{len(df)} 行')
            except Exception as e:
                stats['errors'] += 1
                self.stdout.write(self.style.ERROR(f'  第 {index + 2} 行错误: {e}'))

    def _link_images(self, image_folder, dry_run, stats):
        """从图片目录按文件名匹配货号，写入 media/products 并更新 Product.image"""
        folder = Path(image_folder)

        # 收集 (货号, 本地文件路径)，同一货号多图时优先用“精确匹配”的那张
        by_code = {}
        for f in folder.iterdir():
            if not f.is_file():
                continue
            if f.suffix.lower() not in IMAGE_EXTENSIONS:
                continue
            code, exact = product_code_from_image_name(f.name)
            if not code:
                continue
            if code not in by_code:
                by_code[code] = (f, exact)
            elif exact and not by_code[code][1]:
                by_code[code] = (f, exact)

        self.stdout.write(f'图片目录中共匹配到 {len(by_code)} 个货号')

        for code, (file_path, _) in by_code.items():
            products = list(Product.objects.filter(product_code=code).order_by('-id'))
            if not products:
                continue
            product = products[0]
            if dry_run:
                self.stdout.write(f'  [模拟] {code} -> {product.name} <- {file_path.name}')
                stats['images_linked'] += 1
                continue
            try:
                ext = file_path.suffix.lower()
                dest_name = f'{code}{ext}' if ext else f'{code}.jpg'
                with open(file_path, 'rb') as fp:
                    product.image.save(dest_name, ContentFile(fp.read()), save=True)
                stats['images_linked'] += 1
                if stats['images_linked'] % 50 == 0:
                    self.stdout.write(f'  已关联 {stats["images_linked"]} 张图片')
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  图片关联失败 {code} {file_path.name}: {e}'))
