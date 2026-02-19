
# generate_no_image_list.py
import os
import sys
import django
import pandas as pd
from datetime import datetime

# 设置Django环境
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()

from products.models import Product


def generate_no_image_excel():
    """生成无图片商品的Excel表格"""
    print("📊 正在查找无图片的商品...")
    
    # 查找所有无图片的商品
    no_image_products = Product.objects.filter(image__isnull=True) | Product.objects.filter(image='')
    
    print(f"🔍 找到 {no_image_products.count()} 个无图片商品")
    
    # 准备数据
    product_data = []
    
    for product in no_image_products:
        product_data.append({
            '序号': len(product_data) + 1,
            '货号': product.product_code,
            '产品名称': product.name,
            '规格': product.specification or '',
            '单位': product.unit or '',
            '品牌': product.brand or '',
            '价格': float(product.price),
            '库存数量': product.stock_quantity,
            '分类': product.category.name if product.category else '',
            '完整分类路径': getattr(product, 'category_full_path', '') or (product.category.get_full_path() if product.category else ''),
            '是否上架': '是' if product.is_active else '否',
            '创建时间': product.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            '备注': '需要补充图片'
        })
    
    if not product_data:
        print("🎉 没有找到无图片的商品!")
        return
    
    # 创建DataFrame
    df = pd.DataFrame(product_data)
    
    # 生成文件名（带时间戳）
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'无图片商品列表_{timestamp}.xlsx'
    
    # 保存Excel文件
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='无图片商品', index=False)
        
        # 获取工作表并调整列宽
        worksheet = writer.sheets['无图片商品']
        worksheet.column_dimensions['A'].width = 8   # 序号
        worksheet.column_dimensions['B'].width = 20  # 货号
        worksheet.column_dimensions['C'].width = 40  # 产品名称
        worksheet.column_dimensions['D'].width = 15  # 规格
        worksheet.column_dimensions['E'].width = 8   # 单位
        worksheet.column_dimensions['F'].width = 15  # 品牌
        worksheet.column_dimensions['G'].width = 12  # 价格
        worksheet.column_dimensions['H'].width = 12  # 库存
        worksheet.column_dimensions['I'].width = 20  # 分类
        worksheet.column_dimensions['J'].width = 30  # 完整分类路径
        worksheet.column_dimensions['K'].width = 10  # 是否上架
        worksheet.column_dimensions['L'].width = 20  # 创建时间
        worksheet.column_dimensions['M'].width = 20  # 备注
    
    print(f"✅ Excel文件已生成: {filename}")
    print(f"📋 包含 {len(product_data)} 个无图片商品")
    
    # 显示统计信息
    print(f"\n📈 统计信息:")
    print(f"  总商品数: {Product.objects.count()}")
    print(f"  无图片商品: {len(product_data)}")
    print(f"  有图片商品: {Product.objects.count() - len(product_data)}")
    
    # 显示前5个商品作为示例
    print(f"\n📄 前5个无图片商品示例:")
    for i, product in enumerate(product_data[:5], 1):
        print(f"  {i}. {product['货号']} - {product['产品名称']}")
    
    return filename


# 创建简化版本（用于控制台直接运行）
def quick_generate():
    """快速生成无图片商品列表"""
    import pandas as pd
    from products.models import Product
    
    no_image_products = Product.objects.filter(image__isnull=True) | Product.objects.filter(image='')
    
    data = []
    for product in no_image_products:
        data.append({
            '货号': product.product_code,
            '产品名称': product.name,
            '规格': product.specification or '',
            '价格': float(product.price),
            '库存': product.stock_quantity,
            '分类': product.category.name if product.category else '',
            '状态': '上架' if product.is_active else '下架'
        })
    
    if data:
        df = pd.DataFrame(data)
        filename = '无图片商品列表.xlsx'
        df.to_excel(filename, index=False)
        print(f"✅ 已生成: {filename}")
        print(f"📊 包含 {len(data)} 个商品")
    else:
        print("🎉 没有无图片商品")


if __name__ == "__main__":
    generate_no_image_excel()