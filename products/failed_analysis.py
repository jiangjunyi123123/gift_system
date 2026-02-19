# products/failed_analysis.py
import pandas as pd
import os
from products.models import Product


class FailedAnalysis:
    def __init__(self, excel_file_path):
        self.excel_file_path = excel_file_path

    def analyze_failed_products(self):
        """分析失败的商品"""
        print("🔍 开始分析失败的商品...")

        # 读取Excel文件
        df = pd.read_excel(self.excel_file_path)

        failed_analysis = []

        for index, row in df.iterrows():
            product_code = row['货号']
            product_name = row['产品名称']
            image_url = row['图片']

            print(f"\n--- 分析第 {index + 1} 行 ---")
            print(f"货号: {product_code}")
            print(f"产品: {product_name}")
            print(f"图片URL: {image_url}")

            # 检查商品是否存在
            product = Product.objects.filter(product_code=product_code).first()
            if not product:
                failed_analysis.append({
                    'row': index + 1,
                    'product_code': product_code,
                    'product_name': product_name,
                    'reason': '商品在数据库中不存在',
                    'status': '严重'
                })
                print("❌ 原因: 商品在数据库中不存在")
                continue

            # 检查图片URL
            if not image_url or pd.isna(image_url):
                failed_analysis.append({
                    'row': index + 1,
                    'product_code': product_code,
                    'product_name': product_name,
                    'reason': '图片URL为空',
                    'status': '可修复'
                })
                print("❌ 原因: 图片URL为空")
                continue

            if not str(image_url).startswith('http'):
                failed_analysis.append({
                    'row': index + 1,
                    'product_code': product_code,
                    'product_name': product_name,
                    'reason': '图片URL格式错误',
                    'status': '可修复'
                })
                print("❌ 原因: 图片URL格式错误")
                continue

            # 检查商品当前状态
            current_image = "有图片" if product.image else "无图片"
            failed_analysis.append({
                'row': index + 1,
                'product_code': product_code,
                'product_name': product_name,
                'reason': '未知原因（需要手动检查）',
                'status': '待检查',
                'current_image': current_image
            })
            print("❓ 原因: 未知，需要手动检查")

        # 保存分析结果
        if failed_analysis:
            analysis_df = pd.DataFrame(failed_analysis)
            output_file = 'failed_analysis.xlsx'
            analysis_df.to_excel(output_file, index=False)
            print(f"\n📊 分析完成! 结果已保存到: {output_file}")

            # 统计失败原因
            reason_stats = analysis_df['reason'].value_counts()
            print("\n📈 失败原因统计:")
            for reason, count in reason_stats.items():
                print(f"  {reason}: {count}个")

            status_stats = analysis_df['status'].value_counts()
            print("\n📊 处理状态统计:")
            for status, count in status_stats.items():
                print(f"  {status}: {count}个")

        return failed_analysis


# 使用这个类来分析
def analyze_failed():
    excel_file_path = r'C:\path\to\your\excel\file.xlsx'  # 修改为您的Excel路径
    analyzer = FailedAnalysis(excel_file_path)
    analyzer.analyze_failed_products()


if __name__ == "__main__":
    analyze_failed()