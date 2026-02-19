import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()

from products.models import Product, ProductVariant
from decimal import Decimal

# 查找 Ritter 巧克力
products = Product.objects.filter(name__icontains='Ritter')
if not products.exists():
    products = Product.objects.filter(name__icontains='巧克力')[:1]

if not products.exists():
    products = Product.objects.filter(is_active=True)[:1]

if products.exists():
    product = products.first()
    print(f'找到商品: {product.name}')
    
    # 检查是否已有规格
    if product.variants.exists():
        print(f'已有 {product.variants.count()} 个规格，删除旧规格...')
        product.variants.all().delete()
    
    # 创建颜色规格
    colors = [
        {'spec': '红色', 'price_mult': 1.0},
        {'spec': '金色', 'price_mult': 1.1},
        {'spec': '黄色', 'price_mult': 0.95},
        {'spec': '蓝色', 'price_mult': 1.05}
    ]
    
    base_price = product.price or Decimal('50.00')
    
    for i, color in enumerate(colors):
        variant = ProductVariant.objects.create(
            product=product,
            specification=color['spec'],
            price=base_price * Decimal(str(color['price_mult'])),
            stock_quantity=max(0, product.stock_quantity - i * 2),
            is_default=(i == 0),
            is_active=True
        )
        print(f'  创建规格: {color["spec"]} - ¥{variant.price} (库存: {variant.stock_quantity})')
    
    print(f'\n完成: 为 {product.name} 创建了 {len(colors)} 个颜色规格')
else:
    print('未找到商品')





