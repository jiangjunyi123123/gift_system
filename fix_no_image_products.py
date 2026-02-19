# fix_no_image_products.py
import os
import pandas as pd
import requests
from django.core.files import File
from django.core.files.base import ContentFile
from products.models import Product
from gift_system import settings
import time


class NoImageFixer:
    def __init__(self, excel_file_path):
        self.excel_file_path = excel_file_path
        self.results = []
        
    def find_no_image_products(self):
        """找出所有无图片的商品"""
        print("🔍 查找所有无图片的商品...")
        
        no_image_products = Product.objects.filter(image__isnull=True) | Product.objects.filter(image='')
        no_image_count = no_image_products.count()
        
        print(f"📊 找到 {no_image_count} 个无图片商品")
        
        # 显示前10个
        for product in no_image_products[:10]:
            print(f"  📦 {product.product_code} - {product.name}")
        
        return no_image_products
    
    def get_image_url_from_excel(self, product_code):
        """从Excel中获取商品的图片URL"""
        try:
            df = pd.read_excel(self.excel_file_path)
            
            # 查找对应货号的商品
            product_row = df[df['货号'] == product_code]
            
            if not product_row.empty:
                image_url = product_row.iloc[0]['图片']
                if pd.notna(image_url) and str(image_url).startswith('http'):
                    return str(image_url)
            
            return None
        except Exception as e:
            print(f"❌ 读取Excel失败: {e}")
            return None
    
    def download_and_save_image(self, product, image_url):
        """下载并保存图片"""
        try:
            print(f"⬇️  下载图片: {product.product_code} -> {image_url}")
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(image_url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                # 确定文件扩展名
                file_extension = '.jpg'
                if '.png' in image_url.lower():
                    file_extension = '.png'
                elif '.gif' in image_url.lower():
                    file_extension = '.gif'
                
                filename = f"{product.product_code}{file_extension}"
                
                # 保存图片
                product.image.save(filename, ContentFile(response.content), save=True)
                
                print(f"✅ 图片保存成功: {filename}")
                return True
            else:
                print(f"❌ 下载失败，状态码: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ 处理失败: {e}")
            return False
    
    def process_no_image_products(self, batch_size=20):
        """处理无图片商品"""
        no_image_products = self.find_no_image_products()
        total_count = no_image_products.count()
        
        if total_count == 0:
            print("🎉 没有找到无图片的商品!")
            return
        
        print(f"\n🚀 开始处理 {total_count} 个无图片商品...")
        
        success_count = 0
        failed_count = 0
        
        for index, product in enumerate(no_image_products, 1):
            print(f"\n--- 处理进度: {index}/{total_count} ---")
            print(f"商品: {product.product_code} - {product.name}")
            
            # 从Excel获取图片URL
            image_url = self.get_image_url_from_excel(product.product_code)
            
            if not image_url:
                print("❌ 在Excel中找不到有效的图片URL")
                failed_count += 1
                self.results.append({
                    'product_code': product.product_code,
                    'product_name': product.name,
                    'status': '失败',
                    'reason': 'Excel中无有效图片URL'
                })
                continue
            
            # 下载并保存图片
            if self.download_and_save_image(product, image_url):
                success_count += 1
                self.results.append({
                    'product_code': product.product_code,
                    'product_name': product.name,
                    'status': '成功',
                    'reason': '图片下载并保存成功'
                })
            else:
                failed_count += 1
                self.results.append({
                    'product_code': product.product_code,
                    'product_name': product.name,
                    'status': '失败',
                    'reason': '图片下载失败'
                })
            
            # 每处理一批就暂停一下
            if index % batch_size == 0:
                print(f"⏸️  已处理 {index} 个，暂停3秒...")
                time.sleep(3)
            else:
                time.sleep(0.5)  # 小延迟避免请求过快
        
        # 保存处理结果
        self.save_results()
        
        print(f"\n🎉 处理完成!")
        print(f"✅ 成功: {success_count}")
        print(f"❌ 失败: {failed_count}")
        print(f"📦 总计: {total_count}")
        
        return {
            'success': success_count,
            'failed': failed_count,
            'total': total_count
        }
    
    def save_results(self):
        """保存处理结果到Excel"""
        if self.results:
            results_df = pd.DataFrame(self.results)
            results_file = 'no_image_fix_results.xlsx'
            results_df.to_excel(results_file, index=False)
            print(f"📝 处理结果已保存到: {results_file}")
            
            # 统计失败原因
            if not results_df.empty:
                status_stats = results_df['status'].value_counts()
                print("\n📊 处理结果统计:")
                for status, count in status_stats.items():
                    print(f"  {status}: {count}个")
                
                # 显示失败原因
                failed_results = results_df[results_df['status'] == '失败']
                if not failed_results.empty:
                    reason_stats = failed_results['reason'].value_counts()
                    print("\n📋 失败原因统计:")
                    for reason, count in reason_stats.items():
                        print(f"  {reason}: {count}个")


# 使用示例
def fix_no_images():
    # 请修改为您的Excel文件路径
    excel_file_path = r'C:\Users\Administrator\gift_system_project\product_data.xlsx'
    
    if not os.path.exists(excel_file_path):
        print(f"❌ Excel文件不存在: {excel_file_path}")
        print("📋 请提供正确的Excel文件路径")
        return
    
    fixer = NoImageFixer(excel_file_path)
    result = fixer.process_no_image_products(batch_size=10)  # 每次处理10个


if __name__ == "__main__":
    fix_no_images()