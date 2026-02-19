"""
为所有商品批量创建规格变体
运行方式: python create_all_product_variants.py
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()

from products.models import Product, ProductVariant
from decimal import Decimal

def create_variants_for_all_products():
    """为所有没有规格的商品创建默认规格"""
    
    # 获取所有活跃且没有规格的商品
    products_without_variants = Product.objects.filter(
        is_active=True
    ).exclude(
        variants__isnull=False
    ).distinct()
    
    total_count = products_without_variants.count()
    print(f'📦 找到 {total_count} 个没有规格的商品\n')
    
    if total_count == 0:
        print('✅ 所有商品都已创建规格变体')
        return
    
    # 确认是否继续
    print('⚠️  这将为所有商品创建"标准版"规格变体')
    print('   每个商品将创建一个规格，使用商品的基础价格和库存\n')
    
    created_count = 0
    skipped_count = 0
    error_count = 0
    
    # 批量处理，每100个显示一次进度
    batch_size = 100
    processed = 0
    
    for product in products_without_variants:
        try:
            # 检查是否已有规格（防止重复）
            if product.variants.exists():
                skipped_count += 1
                continue
            
            # 创建标准版规格
            ProductVariant.objects.create(
                product=product,
                specification='标准版',
                price=product.price or Decimal('0.00'),
                stock_quantity=product.stock_quantity or 0,
                is_default=True,
                is_active=True
            )
            
            created_count += 1
            processed += 1
            
            # 每处理100个显示进度
            if processed % batch_size == 0:
                print(f'⏳ 已处理 {processed}/{total_count} 个商品...')
                
        except Exception as e:
            error_count += 1
            print(f'❌ 商品 {product.name} (ID: {product.id}) 创建失败: {e}')
            continue
    
    print(f'\n✅ 批量创建完成！')
    print(f'   - 成功创建: {created_count} 个规格')
    print(f'   - 跳过: {skipped_count} 个（已有规格）')
    print(f'   - 失败: {error_count} 个')
    print(f'\n💡 提示：您可以在 Django Admin 中为商品添加更多规格（如：大号、中号、小号等）')

if __name__ == '__main__':
    create_variants_for_all_products()





