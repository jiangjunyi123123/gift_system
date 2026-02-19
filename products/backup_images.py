# products/backup_images.py
import os
import requests
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
from products.models import Product
from gift_system import settings
import time


class ImageBackup:
    def __init__(self):
        self.backup_dir = os.path.join(settings.BASE_DIR, 'backup_images')
        os.makedirs(self.backup_dir, exist_ok=True)
        
    def backup_all_images(self):
        """备份所有商品的图片到本地"""
        print("🚨 紧急备份所有商品图片...")
        
        products = Product.objects.all()
        total_count = products.count()
        success_count = 0
        failed_count = 0
        
        print(f"📦 需要备份 {total_count} 个商品的图片")
        
        for index, product in enumerate(products, 1):
            print(f"\n--- 备份进度: {index}/{total_count} ---")
            print(f"商品: {product.product_code} - {product.name}")
            
            # 如果已经有本地图片，跳过
            if product.image and hasattr(product.image, 'url'):
                try:
                    # 检查是否是本地图片（不是百草的URL）
                    if 'baicaosoft.com' not in product.image.url:
                        print("✅ 已经是本地图片，跳过")
                        success_count += 1
                        continue
                except:
                    pass
            
            # 从Excel或其他来源获取原始图片URL
            original_url = self.get_original_image_url(product.product_code)
            if not original_url:
                print("❌ 无法获取原始图片URL")
                failed_count += 1
                continue
                
            # 下载并备份图片
            if self.download_and_backup(product, original_url):
                success_count += 1
            else:
                failed_count += 1
            
            # 添加延迟，避免请求过快
            if index % 10 == 0:
                time.sleep(1)
        
        print(f"\n🎉 备份完成!")
        print(f"✅ 成功: {success_count}")
        print(f"❌ 失败: {failed_count}")
        
        return {
            'success': success_count,
            'failed': failed_count,
            'total': total_count
        }
    
    def get_original_image_url(self, product_code):
        """从Excel或其他数据源获取原始图片URL"""
        # 这里需要您提供获取原始图片URL的方法
        # 可能是从Excel文件、数据库备份或其他来源
        
        # 临时方案：如果商品有image字段且是百草的URL，使用它
        product = Product.objects.filter(product_code=product_code).first()
        if product and product.image:
            try:
                image_url = product.image.url
                if 'baicaosoft.com' in image_url:
                    return image_url
            except:
                pass
        
        # TODO: 您需要提供获取原始URL的方法
        # 比如从原始Excel文件中查找
        return None
    
    def download_and_backup(self, product, image_url):
        """下载图片并备份到本地"""
        try:
            print(f"⬇️  下载图片: {image_url}")
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(image_url, headers=headers, timeout=30)
            if response.status_code == 200:
                # 创建临时文件
                with NamedTemporaryFile(delete=False) as temp_file:
                    temp_file.write(response.content)
                    temp_path = temp_file.name
                
                # 确定文件扩展名
                file_extension = '.jpg'
                if 'png' in image_url.lower():
                    file_extension = '.png'
                elif 'gif' in image_url.lower():
                    file_extension = '.gif'
                
                # 备份文件名
                backup_filename = f"{product.product_code}{file_extension}"
                backup_path = os.path.join(self.backup_dir, backup_filename)
                
                # 保存备份
                with open(backup_path, 'wb') as f:
                    f.write(response.content)
                
                print(f"💾 图片备份到: {backup_path}")
                
                # 更新商品图片到本地
                self.update_to_local_image(product, temp_path, backup_filename)
                
                # 清理临时文件
                os.unlink(temp_path)
                
                return True
            else:
                print(f"❌ 下载失败，状态码: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ 备份失败: {e}")
            return False
    
    def update_to_local_image(self, product, image_path, filename):
        """更新商品图片到本地存储"""
        try:
            # 删除旧的图片文件（如果是百草的URL）
            if product.image:
                try:
                    old_path = product.image.path
                    if os.path.exists(old_path) and 'baicaosoft.com' in product.image.url:
                        os.remove(old_path)
                        print("🗑️  删除旧的百草图片")
                except:
                    pass
            
            # 保存到本地
            with open(image_path, 'rb') as f:
                product.image.save(filename, File(f), save=True)
            
            print(f"✅ 更新为本地图片: {filename}")
            return True
            
        except Exception as e:
            print(f"❌ 更新本地图片失败: {e}")
            return False


def emergency_backup():
    """紧急备份命令"""
    print("🚨🚨🚨 紧急图片备份启动 🚨🚨🚨")
    print("⚠️  警告: 百草图片可能随时无法访问!")
    print("💾 开始备份所有图片到本地...")
    
    backup = ImageBackup()
    result = backup.backup_all_images()
    
    print(f"\n📊 备份统计:")
    print(f"总计: {result['total']}")
    print(f"成功: {result['success']}")
    print(f"失败: {result['failed']}")
    
    if result['failed'] > 0:
        print(f"\n❌ 有 {result['failed']} 个图片备份失败，需要手动处理!")


if __name__ == "__main__":
    emergency_backup()