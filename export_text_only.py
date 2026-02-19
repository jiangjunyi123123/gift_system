# export_text_only.py
import os
import pandas as pd
import re

def extract_product_from_filename(filename):
    """从文件名中提取产品信息"""
    # 你的格式：品名：Merci香槟；类别：盒子；型号：小号；库存：12pcs单位：盒；存放位置：WY4F-01-28.png
    # 移除扩展名
    name_without_ext = os.path.splitext(filename)[0]
    
    result = {
        '文件名': filename,
        '品名': '',
        '型号': '',
        '类别': '',
        '库存': '',
        '数量': '',
        '单位': '',
        '存放位置': '',
        '备注': '从文件名提取'
    }
    
    # 使用正则表达式提取
    patterns = [
        (r'品名[:：]\s*([^;；]+)', '品名'),
        (r'名称[:：]\s*([^;；]+)', '品名'),
        (r'型号[:：]\s*([^;；]+)', '型号'),
        (r'规格[:：]\s*([^;；]+)', '型号'),
        (r'类别[:：]\s*([^;；]+)', '类别'),
        (r'分类[:：]\s*([^;；]+)', '类别'),
        (r'库存[:：]\s*([^;；]+)', '库存'),
        (r'数量[:：]\s*([^;；]+)', '库存'),
        (r'存放位置[:：]\s*([^;；]+)', '存放位置'),
        (r'位置[:：]\s*([^;；]+)', '存放位置')
    ]
    
    for pattern, field in patterns:
        match = re.search(pattern, name_without_ext)
        if match:
            result[field] = match.group(1).strip()
    
    # 从库存中提取数字和单位
    if result.get('库存'):
        # 提取数字
        numbers = re.findall(r'\d+', result['库存'])
        if numbers:
            result['数量'] = numbers[0]
        
        # 确定单位
        if 'pcs' in result['库存'].lower():
            result['单位'] = '个'
        elif '盒' in result['库存']:
            result['单位'] = '盒'
        elif '套' in result['库存']:
            result['单位'] = '套'
        elif '箱' in result['库存']:
            result['单位'] = '箱'
        elif '瓶' in result['库存']:
            result['单位'] = '瓶'
    
    return result

def main():
    folder_path = r"C:\Users\Administrator\Downloads\25年国庆4F登记的礼盒品类数量"
    
    if not os.path.exists(folder_path):
        print(f"❌ 文件夹不存在: {folder_path}")
        return
    
    print(f"📂 处理文件夹: {folder_path}")
    
    all_products = []
    
    # 只处理第一层文件
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        
        if os.path.isfile(file_path):
            print(f"处理: {filename}")
            
            # 检查文件扩展名
            ext = os.path.splitext(filename)[1].lower()
            
            if ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp']:
                # 图片文件 - 从文件名提取信息
                product_info = extract_product_from_filename(filename)
                if product_info.get('品名'):
                    all_products.append(product_info)
                    print(f"  ✓ 从图片文件名提取到产品信息")
                else:
                    print(f"  ⚠️  无法从图片文件名提取信息")
            
            elif ext in ['.txt', '.csv', '.md', '.log']:
                # 文本文件 - 尝试读取
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read().strip()
                    
                    if content:
                        # 假设文本内容就是产品信息
                        product_info = extract_product_from_filename(content)
                        if not product_info.get('品名'):
                            # 如果没有提取到，尝试从内容本身提取
                            product_info = extract_product_from_filename(filename)
                        
                        product_info['文件名'] = filename
                        product_info['备注'] = '从文本文件提取'
                        
                        if product_info.get('品名'):
                            all_products.append(product_info)
                            print(f"  ✓ 从文本文件提取到产品信息")
                        else:
                            print(f"  ⚠️  无法从文本文件提取信息")
                    else:
                        print(f"  ⚠️  文本文件为空")
                
                except Exception as e:
                    print(f"  ❌ 读取文本文件失败: {str(e)}")
            
            else:
                print(f"  ⚠️  跳过不支持的文件类型: {ext}")
    
    # 导出到Excel
    if all_products:
        df = pd.DataFrame(all_products)
        
        # 重新排列列
        column_order = ['品名', '型号', '类别', '数量', '库存', '单位', '存放位置', '文件名', '备注']
        existing_columns = [col for col in column_order if col in df.columns]
        df = df[existing_columns]
        
        output_file = "产品信息_从文件名提取.xlsx"
        df.to_excel(output_file, index=False)
        
        print(f"\n✅ 成功导出 {len(all_products)} 条记录到: {output_file}")
        print("\n📋 数据预览:")
        print(df.head(10).to_string(index=False))
        
        # 统计
        print(f"\n📊 统计:")
        print(f"总产品数: {len(all_products)}")
        
        if '数量' in df.columns:
            try:
                df['数量'] = pd.to_numeric(df['数量'], errors='coerce')
                total = df['数量'].sum()
                print(f"总数量: {total:.0f}")
            except:
                pass
        
        # 显示一些示例
        print(f"\n🎯 示例文件名解析:")
        for i, product in enumerate(all_products[:3], 1):
            print(f"{i}. 文件名: {product.get('文件名', 'N/A')}")
            print(f"   品名: {product.get('品名', 'N/A')}")
            print(f"   型号: {product.get('型号', 'N/A')}")
            print(f"   数量: {product.get('数量', 'N/A')}")
            print(f"   位置: {product.get('存放位置', 'N/A')}")
            print()
    
    else:
        print("❌ 没有提取到任何产品信息")

if __name__ == "__main__":
    main()