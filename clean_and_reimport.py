# -*- coding: utf-8 -*-
"""
清洗CSV + 同步数据库
1. 删除CSV中单位为 箱/包/袋 的行
2. 剩余行单位统一改为 pcs
3. 生成新CSV
4. 同步更新数据库（更新已有记录、删除多余记录、导入缺失记录）
"""
import os
import sys
import pandas as pd

# ========== 第一步：清洗CSV ==========
INPUT_CSV = r'D:\gift_system_project2\产品_202602142332.csv'
OUTPUT_CSV = r'D:\gift_system_project2\产品_cleaned.csv'

REMOVE_UNITS = {'箱', '包', '袋'}

print('=' * 60)
print('第一步：清洗CSV文件')
print('=' * 60)

df = pd.read_csv(INPUT_CSV, encoding='utf-8')
print(f'原始CSV行数: {len(df)}')

# 统计要删除的行
unit_col = '单位'
df[unit_col] = df[unit_col].fillna('').astype(str).str.strip()

remove_mask = df[unit_col].isin(REMOVE_UNITS)
removed_df = df[remove_mask]
kept_df = df[~remove_mask].copy()

print(f'删除行数（箱/包/袋）: {len(removed_df)}')
print(f'保留行数: {len(kept_df)}')

# 显示被删除的行的分布
if len(removed_df) > 0:
    print(f'\n被删除行的单位分布:')
    for unit, count in removed_df[unit_col].value_counts().items():
        print(f'  {unit}: {count} 行')

# 检查删除后是否有同货号的产品丢失（只有箱/包/袋，没有基本单位的产品）
removed_codes = set(removed_df['货号'].dropna().astype(str).str.strip())
kept_codes = set(kept_df['货号'].dropna().astype(str).str.strip())
lost_codes = removed_codes - kept_codes

if lost_codes:
    print(f'\n⚠️ 以下 {len(lost_codes)} 个货号只有箱/包/袋行，删除后将丢失:')
    for code in sorted(lost_codes):
        rows = removed_df[removed_df['货号'].astype(str).str.strip() == code]
        for _, r in rows.iterrows():
            print(f'  {code} | {r["产品名称"]} | 单位={r[unit_col]} | 库存={r["库存数"]} | 售价={r["标准售价"]}')
    # 对于只有箱/包/袋的产品，保留第一行但改单位为pcs
    print(f'  → 这些产品的第一行将被保留并改单位为pcs')
    for code in lost_codes:
        rows = removed_df[removed_df['货号'].astype(str).str.strip() == code]
        first_row = rows.iloc[0:1].copy()
        kept_df = pd.concat([kept_df, first_row], ignore_index=True)

# 将所有单位统一改为 pcs
kept_df[unit_col] = 'pcs'

print(f'\n最终CSV行数: {len(kept_df)}')

# 保存新CSV
kept_df.to_csv(OUTPUT_CSV, index=False, encoding='utf-8-sig')
print(f'新CSV已保存: {OUTPUT_CSV}')

# ========== 第二步：同步数据库 ==========
print('\n' + '=' * 60)
print('第二步：同步数据库')
print('=' * 60)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')

import django
django.setup()

from django.db import transaction
from products.models import Product, Category

# 构建CSV中的货号→数据映射（清洗后）
csv_products = {}
for _, row in kept_df.iterrows():
    code = str(row.get('货号', '')).strip()
    if not code or code == 'nan':
        continue
    spec = str(row.get('规格', '')).strip()
    key = (code, spec) if spec and spec != 'nan' else (code, '')

    try:
        price = float(str(row.get('标准售价', 0)).replace(',', '') or 0)
    except (ValueError, TypeError):
        price = 0.0
    try:
        stock = int(float(str(row.get('库存数', 0)).replace(',', '') or 0))
    except (ValueError, TypeError):
        stock = 0

    csv_products[key] = {
        'name': str(row.get('产品名称', '')).strip(),
        'code': code,
        'spec': spec if spec != 'nan' else '',
        'unit': 'pcs',
        'price': price,
        'stock': stock,
        'category': str(row.get('类别', '')).strip(),
        'brand': str(row.get('品牌', '')).strip(),
    }

print(f'CSV中唯一商品条目: {len(csv_products)}')

# 更新数据库中的记录
db_products = Product.objects.all()
print(f'数据库中现有商品: {db_products.count()}')

updated = 0
deleted = 0
unit_fixed = 0

with transaction.atomic():
    for product in db_products:
        code = (product.product_code or '').strip()
        spec = (product.specification or '').strip()
        key = (code, spec)

        # 检查该产品的单位是否是箱/包/袋
        current_unit = (product.unit or '').strip()

        if key in csv_products:
            data = csv_products[key]
            changed = False

            # 更新单位为 pcs
            if current_unit != 'pcs':
                product.unit = 'pcs'
                changed = True
                unit_fixed += 1

            # 如果当前单位是箱/包/袋，用CSV中的正确数据更新库存和价格
            if current_unit in REMOVE_UNITS:
                product.stock_quantity = data['stock']
                product.price = data['price']
                changed = True

            if changed:
                product.save()
                updated += 1
        else:
            # 数据库中有但CSV中没有的 - 只更新单位
            if current_unit in REMOVE_UNITS or (current_unit and current_unit != 'pcs'):
                product.unit = 'pcs'
                product.save()
                unit_fixed += 1
                updated += 1

print(f'\n数据库同步结果:')
print(f'  更新记录: {updated}')
print(f'  单位修正为pcs: {unit_fixed}')

# ========== 第三步：导入CSV中数据库没有的新记录 ==========
print('\n' + '=' * 60)
print('第三步：导入新记录')
print('=' * 60)

existing_keys = set()
for p in Product.objects.all():
    code = (p.product_code or '').strip()
    spec = (p.specification or '').strip()
    existing_keys.add((code, spec))

# 也检查只按code匹配（有些可能规格不完全一致）
existing_codes = set()
for p in Product.objects.all():
    existing_codes.add((p.product_code or '').strip())

new_count = 0
with transaction.atomic():
    for key, data in csv_products.items():
        code, spec = key
        if key not in existing_keys and code not in existing_codes:
            # 获取或创建分类
            cat_name = data['category'] or '未分类'
            if cat_name == 'nan':
                cat_name = '未分类'
            category, _ = Category.objects.get_or_create(name=cat_name)

            Product.objects.create(
                product_code=data['code'],
                name=data['name'],
                specification=data['spec'],
                unit='pcs',
                price=data['price'],
                stock_quantity=data['stock'],
                category=category,
                brand=data['brand'] if data['brand'] != 'nan' else '',
            )
            new_count += 1

print(f'新导入记录: {new_count}')

# ========== 汇总 ==========
print('\n' + '=' * 60)
print('完成！汇总')
print('=' * 60)
print(f'CSV: 原始 {len(df)} 行 → 清洗后 {len(kept_df)} 行（删除 {len(removed_df)} 行箱/包/袋）')
print(f'数据库: 更新 {updated} 条，新导入 {new_count} 条')
print(f'单位统一修正为 pcs: {unit_fixed} 条')
print(f'新CSV文件: {OUTPUT_CSV}')
