#!/usr/bin/env python
"""
商品图片状态检查脚本
检查数据库中哪些商品有/无图片
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()

from products.models import Product
from django.conf import settings

def check_images():
    print("=" * 60)
    print("📊 商品图片状态检查")
    print("=" * 60)
    
    # 统计数据
    total = Product.objects.count()
    with_image = Product.objects.exclude(image='').count()
    without_image = Product.objects.filter(image='').count()
    
    print(f"\n📈 统计信息：")
    print(f"   总商品数：{total}")
    print(f"   有图片：{with_image} ({with_image/total*100:.1f}%)" if total > 0 else "   有图片：0")
    print(f"   无图片：{without_image} ({without_image/total*100:.1f}%)" if total > 0 else "   无图片：0")
    
    # 检查 media 目录
    media_root = settings.MEDIA_ROOT
    products_dir = os.path.join(media_root, 'products')
    
    print(f"\n📁 文件系统检查：")
    print(f"   MEDIA_ROOT: {media_root}")
    print(f"   products 目录: {products_dir}")
    print(f"   目录存在: {'✅' if os.path.exists(products_dir) else '❌'}")
    
    if os.path.exists(products_dir):
        files = [f for f in os.listdir(products_dir) if os.path.isfile(os.path.join(products_dir, f))]
        print(f"   图片文件数: {len(files)}")
        if files:
            print(f"   示例文件: {', '.join(files[:5])}")
    
    # 无图片商品列表
    if without_image > 0:
        print(f"\n⚠️  {without_image} 个商品缺少图片：")
        for p in Product.objects.filter(image='')[:10]:
            print(f"   - ID: {p.id:4d} | 货号: {p.product_code:15s} | 名称: {p.name}")
        if without_image > 10:
            print(f"   ... 还有 {without_image - 10} 个商品")
    
    # 有图片商品示例
    if with_image > 0:
        print(f"\n✅ 有图片的商品示例：")
        for p in Product.objects.exclude(image='')[:5]:
            image_path = p.image.path if p.image else 'N/A'
            image_url = p.image.url if p.image else 'N/A'
            file_exists = os.path.exists(image_path) if p.image else False
            status = '✅' if file_exists else '❌ 文件丢失'
            print(f"   - {p.name}")
            print(f"     URL: {image_url}")
            print(f"     路径: {image_path}")
            print(f"     状态: {status}")
    
    # 图片文件孤立检查（文件存在但数据库无记录）
    if os.path.exists(products_dir):
        db_images = set(Product.objects.exclude(image='').values_list('image', flat=True))
        db_images = {os.path.basename(img) for img in db_images}
        
        fs_images = set(f for f in os.listdir(products_dir) if os.path.isfile(os.path.join(products_dir, f)))
        
        orphan_files = fs_images - db_images
        if orphan_files:
            print(f"\n🔍 发现 {len(orphan_files)} 个孤立文件（文件存在但数据库无记录）：")
            for f in list(orphan_files)[:10]:
                print(f"   - {f}")
            if len(orphan_files) > 10:
                print(f"   ... 还有 {len(orphan_files) - 10} 个文件")
    
    print("\n" + "=" * 60)
    print("✅ 检查完成")
    print("=" * 60)
    
    # 修复建议
    print("\n💡 修复建议：")
    if without_image > 0:
        print("   1. 通过 Django Admin 上传图片")
        print(f"      访问: http://localhost:8000/admin/products/product/")
        print("   2. 或批量导入图片（如果有备份）")
    if with_image > 0 and without_image == 0:
        print("   ✅ 所有商品都有图片，如果前端仍显示不出，检查：")
        print("      - 后端是否启动（python manage.py runserver）")
        print("      - CORS 配置（settings.py）")
        print("      - 前端 API_BASE_URL 配置")
    
    return {
        'total': total,
        'with_image': with_image,
        'without_image': without_image
    }

if __name__ == '__main__':
    check_images()
