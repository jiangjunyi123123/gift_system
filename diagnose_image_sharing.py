"""
诊断脚本：检查商品图片共享情况
查看是否有多个商品使用同一张图片
"""
import os
import django
from collections import defaultdict

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()

from products.models import Product
from django.conf import settings

def diagnose_image_sharing():
    """诊断图片共享情况"""
    print("="*80)
    print("🔍 商品图片共享诊断")
    print("="*80)
    
    # 获取所有有图片的商品
    products_with_image = Product.objects.exclude(image='').exclude(image__isnull=True)
    total = products_with_image.count()
    
    print(f"\n📊 总共有 {total} 个商品有图片\n")
    
    # 按不同方式分组统计
    by_filename = defaultdict(list)
    by_filepath = defaultdict(list)
    by_url = defaultdict(list)
    
    file_not_found = []
    no_path = []
    
    for product in products_with_image:
        try:
            # 方法1: 按文件名分组
            image_str = str(product.image)
            if image_str:
                filename = os.path.basename(image_str)
                by_filename[filename.lower()].append(product)
            
            # 方法2: 按实际文件路径分组
            if hasattr(product.image, 'path'):
                try:
                    file_path = product.image.path
                    if os.path.exists(file_path):
                        normalized_path = os.path.normpath(file_path).lower()
                        by_filepath[normalized_path].append(product)
                    else:
                        file_not_found.append((product, file_path))
                except Exception as e:
                    no_path.append((product, str(e)))
            
            # 方法3: 按URL分组
            try:
                url = product.image.url
                by_url[url].append(product)
            except:
                pass
                
        except Exception as e:
            print(f"⚠️  商品 {product.id} ({product.product_code}) 处理出错: {e}")
    
    # 显示统计结果
    print("📋 按文件名分组（相同文件名）:")
    shared_by_filename = {k: v for k, v in by_filename.items() if len(v) > 1}
    print(f"   共有 {len(shared_by_filename)} 组商品使用相同文件名")
    if shared_by_filename:
        for filename, products in list(shared_by_filename.items())[:10]:
            print(f"   - {filename}: {len(products)} 个商品")
            for p in products[:3]:
                print(f"     • {p.product_code} - {p.name} ({p.specification or '无规格'})")
    
    print(f"\n📋 按实际文件路径分组（相同文件）:")
    shared_by_filepath = {k: v for k, v in by_filepath.items() if len(v) > 1}
    print(f"   共有 {len(shared_by_filepath)} 组商品使用相同文件")
    if shared_by_filepath:
        for filepath, products in list(shared_by_filepath.items())[:10]:
            print(f"   - {os.path.basename(filepath)}: {len(products)} 个商品")
            for p in products[:3]:
                print(f"     • {p.product_code} - {p.name} ({p.specification or '无规格'})")
    
    print(f"\n📋 按URL分组（相同URL）:")
    shared_by_url = {k: v for k, v in by_url.items() if len(v) > 1}
    print(f"   共有 {len(shared_by_url)} 组商品使用相同URL")
    if shared_by_url:
        for url, products in list(shared_by_url.items())[:10]:
            print(f"   - {url[:60]}...: {len(products)} 个商品")
            for p in products[:3]:
                print(f"     • {p.product_code} - {p.name} ({p.specification or '无规格'})")
    
    if file_not_found:
        print(f"\n⚠️  有 {len(file_not_found)} 个商品的图片文件不存在")
    
    if no_path:
        print(f"\n⚠️  有 {len(no_path)} 个商品无法获取文件路径")
    
    # 总结
    print(f"\n{'='*80}")
    print("📊 总结:")
    print(f"   按文件名相同: {len(shared_by_filename)} 组")
    print(f"   按文件路径相同: {len(shared_by_filepath)} 组")
    print(f"   按URL相同: {len(shared_by_url)} 组")
    
    if shared_by_filepath:
        print(f"\n✅ 发现 {len(shared_by_filepath)} 组商品共用图片文件，可以合并！")
    elif shared_by_filename:
        print(f"\n💡 发现 {len(shared_by_filename)} 组商品使用相同文件名，但可能是不同文件")
    else:
        print(f"\n❓ 未发现明显的图片共享，可能需要检查图片内容是否相同")

if __name__ == '__main__':
    diagnose_image_sharing()

