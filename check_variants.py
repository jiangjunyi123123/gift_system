import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()

from products.models import Product, ProductVariant

# 查找所有包含"宫廷"的商品
products = Product.objects.filter(name__icontains='宫廷')[:10]

print(f'找到 {products.count()} 个宫廷相关商品:\n')

for product in products:
    variant_count = product.variants.count()
    print(f'商品: {product.name}')
    print(f'  规格数量: {variant_count}')
    if variant_count > 0:
        for v in product.variants.all()[:3]:
            print(f'    - {v.specification}: ¥{v.price} (库存: {v.stock_quantity})')
    print()





