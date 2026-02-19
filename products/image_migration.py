# products/image_migration.py
import pandas as pd
import requests
import os
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
from products.models import Product
from gift_system import settings
import time


class ExcelImageMigrator:
    def __init__(self, excel_file_path):
        self.excel_file_path = excel_file_path
        self.download_dir = os.path.join(settings.BASE_DIR, 'temp_images')
        os.makedirs(self.download_dir, exist_ok=True)

    def read_excel_data(self):
        """读取Excel文件数据"""
        try:
            # 读取Excel，假设第一行是标题
            df = pd.read_excel(self.excel_file_path)
            print(f"📊 成功读取Excel文件，共 {len(df)} 行数据")
            print(f"📋 列名: {df.columns.tolist()}")

            # 检查必要的列是否存在
            required_columns = ['货号', '产品名称', '图片']
            missing_columns = [col for col in required_columns if col not in df.columns]

            if missing_columns:
                print(f"❌ 缺少必要的列: {missing_columns}")
                return None

            return df
        except Exception as e:
            print(f"❌ 读取Excel文件失败: {e}")
            return None

    def download_image(self, image_url, product_code):
        """下载图片到临时文件"""
        try:
            if not image_url or pd.isna(image_url):
                return None

            print(f"⬇️  下载图片: {product_code} -> {image_url}")

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(image_url, headers=headers, timeout=30)
            if response.status_code == 200:
                # 创建临时文件
                file_extension = '.jpg'  # 默认jpg，可以根据URL判断
                if '.png' in image_url.lower():
                    file_extension = '.png'
                elif '.gif' in image_url.lower():
                    file_extension = '.gif'

                filename = f"{product_code}{file_extension}"
                filepath = os.path.join(self.download_dir, filename)

                with open(filepath, 'wb') as f:
                    f.write(response.content)

                print(f"✅ 图片下载成功: {filename}")
                return filepath
            else:
                print(f"❌ 图片下载失败，状态码: {response.status_code}")
                return None

        except Exception as e:
            print(f"❌ 下载图片异常: {e}")
            return None

    def update_product_image(self, product_code, image_path):
        """更新商品图片"""
        try:
            # 查找商品
            product = Product.objects.filter(product_code=product_code).first()
            if not product:
                print(f"❌ 商品不存在: {product_code}")
                return False

            # 删除旧的图片
            if product.image:
                old_image_path = product.image.path
                if os.path.exists(old_image_path):
                    os.remove(old_image_path)
                    print(f"🗑️  删除旧图片: {old_image_path}")

            # 保存新图片
            with open(image_path, 'rb') as f:
                image_file = File(f)
                filename = os.path.basename(image_path)
                product.image.save(filename, image_file, save=True)

            print(f"✅ 更新商品图片成功: {product_code}")
            return True

        except Exception as e:
            print(f"❌ 更新商品图片失败 {product_code}: {e}")
            return False

    def migrate_images(self, start_row=0, batch_size=50):
        """批量迁移图片"""
        df = self.read_excel_data()
        if df is None:
            return

        success_count = 0
        failed_count = 0
        skipped_count = 0

        print(f"🚀 开始处理图片迁移，从第 {start_row} 行开始，批次大小: {batch_size}")

        for index, row in df.iterrows():
            if index < start_row:
                continue

            if index >= start_row + batch_size and batch_size > 0:
                break

            product_code = row['货号']
            product_name = row['产品名称']
            image_url = row['图片']

            print(f"\n--- 处理第 {index + 1} 行 ---")
            print(f"货号: {product_code}")
            print(f"产品: {product_name}")
            print(f"图片URL: {image_url}")

            # 检查商品是否存在
            product = Product.objects.filter(product_code=product_code).first()
            if not product:
                print(f"❌ 商品不存在，跳过: {product_code}")
                failed_count += 1
                continue

            # 检查图片URL是否有效
            if not image_url or pd.isna(image_url) or not str(image_url).startswith('http'):
                print(f"⏭️  图片URL无效，跳过: {image_url}")
                skipped_count += 1
                continue

            # 下载图片
            image_path = self.download_image(image_url, product_code)
            if not image_path:
                failed_count += 1
                continue

            # 更新商品图片
            if self.update_product_image(product_code, image_path):
                success_count += 1
            else:
                failed_count += 1

            # 清理临时文件
            try:
                if os.path.exists(image_path):
                    os.remove(image_path)
                    print(f"🧹 清理临时文件: {image_path}")
            except Exception as e:
                print(f"⚠️  清理临时文件失败: {e}")

            # 添加延迟避免请求过快
            time.sleep(0.5)

        print(f"\n🎉 迁移完成!")
        print(f"✅ 成功: {success_count}")
        print(f"❌ 失败: {failed_count}")
        print(f"⏭️  跳过: {skipped_count}")

        return {
            'success': success_count,
            'failed': failed_count,
            'skipped': skipped_count
        }


# 使用示例
def run_image_migration():
    """运行图片迁移"""
    excel_file_path = r'C:\path\to\your\excel\file.xlsx'  # 修改为您的Excel文件路径

    migrator = ExcelImageMigrator(excel_file_path)

    # 先测试前5个
    print("🧪 测试前5个商品...")
    result = migrator.migrate_images(start_row=0, batch_size=5)

    if result['success'] > 0:
        print("\n🎯 测试成功，继续处理剩余商品...")
        # 处理剩余商品（从第5行开始）
        migrator.migrate_images(start_row=5, batch_size=0)  # batch_size=0 表示处理所有
    else:
        print("\n❌ 测试失败，请检查问题")


if __name__ == "__main__":
    run_image_migration()