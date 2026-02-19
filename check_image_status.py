# check_image_status.py
import os
from django.conf import settings
from products.models import Product


def check_image_references():
    """检查系统当前使用的图片类型"""
    print("🔍 检查系统图片引用状态...")
    
    products = Product.objects.all()
    total_products = products.count()
    
    # 统计不同类型
    stats = {
        'baicao_url': 0,      # 百草URL图片
        'local_media': 0,     # 本地media图片
        'no_image': 0,        # 无图片
        'broken_image': 0,    # 图片文件损坏
        'baicao_products': [],  # 仍使用百草图片的商品列表
    }
    
    print(f"📊 总共 {total_products} 个商品")
    print("\n📋 检查每个商品的图片状态:")
    
    for product in products:
        product_info = f"{product.product_code} - {product.name}"
        
        if not product.image:
            stats['no_image'] += 1
            print(f"❌ {product_info} - 无图片")
            continue
        
        try:
            # 获取图片URL
            image_url = product.image.url
            
            # 判断图片类型
            if 'baicaosoft.com' in image_url:
                stats['baicao_url'] += 1
                stats['baicao_products'].append({
                    'id': product.id,
                    'product_code': product.product_code,
                    'name': product.name,
                    'image_url': image_url
                })
                print(f"⚠️  {product_info} - 百草URL: {image_url}")
                
            elif 'media' in image_url or 'localhost' in image_url or '127.0.0.1' in image_url:
                stats['local_media'] += 1
                
                # 检查本地文件是否存在
                if hasattr(product.image, 'path'):
                    file_path = product.image.path
                    if os.path.exists(file_path):
                        file_size = os.path.getsize(file_path)
                        print(f"✅ {product_info} - 本地图片 ({file_size} bytes)")
                    else:
                        stats['broken_image'] += 1
                        print(f"❌ {product_info} - 本地图片文件不存在")
                else:
                    print(f"✅ {product_info} - 本地media图片")
                    
            else:
                print(f"❓ {product_info} - 未知类型: {image_url}")
                
        except Exception as e:
            stats['broken_image'] += 1
            print(f"💥 {product_info} - 图片异常: {e}")
    
    # 输出统计结果
    print(f"\n📈 图片引用状态统计:")
    print(f"  ✅ 本地media图片: {stats['local_media']}")
    print(f"  ⚠️  百草URL图片: {stats['baicao_url']}")
    print(f"  ❌ 无图片: {stats['no_image']}")
    print(f"  💥 图片异常: {stats['broken_image']}")
    print(f"  📦 总计: {total_products}")
    
    # 显示仍使用百草图片的商品（前10个）
    if stats['baicao_products']:
        print(f"\n🚨 仍有 {len(stats['baicao_products'])} 个商品使用百草图片:")
        for product in stats['baicao_products'][:10]:
            print(f"  📦 {product['product_code']} - {product['name']}")
    
    return stats


def check_media_directory():
    """检查media目录中的实际图片文件"""
    print(f"\n📁 检查media目录内容...")
    
    media_products_dir = os.path.join(settings.MEDIA_ROOT, 'products')
    
    if os.path.exists(media_products_dir):
        media_files = []
        total_size = 0
        
        for file in os.listdir(media_products_dir):
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                file_path = os.path.join(media_products_dir, file)
                file_size = os.path.getsize(file_path)
                media_files.append({
                    'name': file,
                    'size': file_size,
                    'path': file_path
                })
                total_size += file_size
        
        print(f"📊 media目录中有 {len(media_files)} 个图片文件")
        print(f"💾 总大小: {total_size / 1024 / 1024:.2f} MB")
        
        # 显示文件示例
        if media_files:
            print("📄 文件示例:")
            for file_info in media_files[:5]:
                print(f"  {file_info['name']} ({file_info['size']} bytes)")
    else:
        print("❌ media/products 目录不存在")


# 执行检查
if __name__ == "__main__":
    print("🚀 开始检查系统图片引用状态...")
    
    # 检查数据库引用
    stats = check_image_references()
    
    # 检查media目录
    check_media_directory()
    
    print(f"\n🎉 检查完成!")
    
    # 给出建议
    if stats['baicao_url'] > 0:
        print(f"\n🚨 紧急建议:")
        print(f"  仍有 {stats['baicao_url']} 个商品使用百草图片!")
        print(f"  建议立即迁移到本地media!")