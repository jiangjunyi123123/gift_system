"""
为现有商品创建规格变体示例
运行方式: python manage.py shell < create_product_variants.py
或: python manage.py runscript create_product_variants
"""
from products.models import Product, ProductVariant

def create_variants():
    """为前10个商品创建示例规格变体"""
    products = Product.objects.filter(is_active=True)[:10]
    
    created_count = 0
    for product in products:
        # 检查是否已有规格变体
        if product.variants.exists():
            print(f"⏭️  商品 {product.name} 已有规格变体，跳过")
            continue
        
        # 创建3个示例规格
        variants_data = [
            {
                'specification': '标准版',
                'price': product.price,
                'stock_quantity': product.stock_quantity,
                'is_default': True
            },
            {
                'specification': '豪华版',
                'price': product.price * 1.2,  # 价格增加20%
                'stock_quantity': max(0, product.stock_quantity - 5),
                'is_default': False
            },
            {
                'specification': '经济版',
                'price': product.price * 0.8,  # 价格减少20%
                'stock_quantity': max(0, product.stock_quantity - 3),
                'is_default': False
            }
        ]
        
        for variant_data in variants_data:
            ProductVariant.objects.create(
                product=product,
                **variant_data
            )
        
        created_count += 1
        print(f"✅ 为商品 {product.name} 创建了 {len(variants_data)} 个规格变体")
    
    print(f"\n🎉 共为 {created_count} 个商品创建了规格变体")

if __name__ == '__main__':
    import django
    django.setup()
    create_variants()





