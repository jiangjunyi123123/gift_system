import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()

from products.models import Product, ProductVariant
from decimal import Decimal

# 查找红色中世纪宫廷方形礼盒
product = Product.objects.filter(name__icontains='红色中世纪宫廷方形').first()

if not product:
    # 尝试查找其他宫廷相关商品
    product = Product.objects.filter(name__icontains='宫廷').filter(name__icontains='方形').first()

if product:
    print(f'找到商品: {product.name}')
    
    # 检查是否已有规格
    if product.variants.exists():
        print(f'已有 {product.variants.count()} 个规格，删除旧规格...')
        product.variants.all().delete()
    
    # 创建尺寸规格
    variants_data = [
        {'spec': '小号', 'price': '10.00', 'stock': 20, 'is_default': True},
        {'spec': '中号', 'price': '15.00', 'stock': 15, 'is_default': False},
        {'spec': '大号', 'price': '21.60', 'stock': 10, 'is_default': False}
    ]
    
    for vd in variants_data:
        variant = ProductVariant.objects.create(
            product=product,
            specification=vd['spec'],
            price=Decimal(vd['price']),
            stock_quantity=vd['stock'],
            is_default=vd['is_default'],
            is_active=True
        )
        print(f'  ✅ 创建规格: {vd["spec"]} - ¥{variant.price} (库存: {variant.stock_quantity})')
    
    print(f'\n🎉 为 {product.name} 创建了 {len(variants_data)} 个尺寸规格')
else:
    print('❌ 未找到相关商品，请手动在 Django Admin 中创建规格')





