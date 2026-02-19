# products/fix_failed.py
import pandas as pd
import requests
import os
from django.core.files import File
from products.models import Product


class FailedFixer:
    def __init__(self, excel_file_path):
        self.excel_file_path = excel_file_path

    def fix_missing_products(self):
        """修复数据库中不存在的商品"""
        print("🔧 开始修复缺失的商品...")

        df = pd.read_excel(self.excel_file_path)
        fixed_count = 0

        for index, row in df.iterrows():
            product_code = row['货号']
            product_name = row['产品名称']

            # 检查商品是否存在
            if not Product.objects.filter(product_code=product_code).exists():
                print(f"➕ 创建缺失商品: {product_code} - {product_name}")

                try:
                    # 创建基础商品记录
                    product = Product(
                        product_code=product_code,
                        name=product_name,
                        price=0,  # 默认价格
                        stock_quantity=0,  # 默认库存
                        is_active=False  # 默认不下架
                    )
                    product.save()
                    fixed_count += 1
                    print(f"✅ 创建成功: {product_code}")

                except Exception as e:
                    print(f"❌ 创建失败 {product_code}: {e}")

        print(f"🎯 修复完成! 共创建 {fixed_count} 个缺失商品")
        return fixed_count

    def retry_failed_images(self, retry_list=None):
        """重试失败的图片下载"""
        print("🔄 开始重试失败的图片下载...")

        df = pd.read_excel(self.excel_file_path)
        success_count = 0

        for index, row in df.iterrows():
            product_code = row['货号']
            image_url = row['图片']

            # 如果指定了重试列表，只处理列表中的商品
            if retry_list and product_code not in retry_list:
                continue

            print(f"🔄 重试: {product_code}")

            # 下载图片
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                response = requests.get(image_url, headers=headers, timeout=30)

                if response.status_code == 200:
                    # 查找商品
                    product = Product.objects.filter(product_code=product_code).first()
                    if product:
                        # 删除旧图片
                        if product.image:
                            try:
                                old_path = product.image.path
                                if os.path.exists(old_path):
                                    os.remove(old_path)
                            except:
                                pass

                        # 保存新图片
                        from django.core.files.base import ContentFile
                        file_extension = '.jpg'
                        if '.png' in image_url.lower():
                            file_extension = '.png'

                        filename = f"{product_code}{file_extension}"
                        product.image.save(filename, ContentFile(response.content), save=True)

                        success_count += 1
                        print(f"✅ 重试成功: {product_code}")
                    else:
                        print(f"❌ 商品不存在: {product_code}")
                else:
                    print(f"❌ 下载失败: {product_code}, 状态码: {response.status_code}")

            except Exception as e:
                print(f"❌ 重试异常 {product_code}: {e}")

        print(f"🎯 重试完成! 成功: {success_count}")
        return success_count


# 使用示例
def fix_failed_products():
    excel_file_path = r'C:\path\to\your\excel\file.xlsx'  # 修改为您的Excel路径

    fixer = FailedFixer(excel_file_path)

    # 1. 先修复缺失的商品
    fixer.fix_missing_products()

    # 2. 重试所有失败的图片
    fixer.retry_failed_images()


if __name__ == "__main__":
    fix_failed_products()