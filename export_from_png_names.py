# export_from_png_names.py
import os
import pandas as pd
import re

def parse_png_filename(filename):
    """
    解析PNG文件名格式：
    品名：Merci香槟；类别：盒子；型号：小号；库存：12pcs单位：盒；存放位置：WY4F-01-28.png
    """
    # 移除.png扩展名
    if filename.lower().endswith('.png'):
        name_without_ext = filename[:-4]
    else:
        name_without_ext = filename
    
    result = {
        '原始文件名': filename,
        '品名': '',
        '型号': '',
        '类别': '',
        '库存': '',
        '数量': '',
        '单位': '',
        '存放位置': ''
    }
    
    # 按分号分割
    parts = name_without_ext.split('；')
    
    for part in parts:
        part = part.strip()
        if '：' in part:
            key, value = part.split('：', 1)
            key = key.strip()
            value = value.strip()
            
            if key == '品名':
                result['品名'] = value
            elif key == '类别':
                result['类别'] = value
            elif key == '型号':
                result['型号'] = value
            elif key == '库存':
                result['库存'] = value
                # 提取数字
                numbers = re.findall(r'\d+', value)
                if numbers:
                    result['数量'] = numbers[0]
                
                # 提取单位
                if 'pcs' in value.lower():
                    result['单位'] = '个'
                elif '盒' in value:
                    result['单位'] = '盒'
                elif '套' in value:
                    result['单位'] = '套'
                elif '箱' in value:
                    result['单位'] = '箱'
                elif '瓶' in value:
                    result['单位'] = '瓶'
                elif '袋' in value:
                    result['单位'] = '袋'
            elif key == '存放位置':
                result['存放位置'] = value
    
    return result

def main():
    folder_path = r"C:\Users\Administrator\Downloads\25年国庆4F登记的礼盒品类数量"
    
    if not os.path.exists(folder_path):
        print(f"❌ 文件夹不存在: {folder_path}")
        return
    
    print(f"📂 扫描文件夹: {folder_path}")
    
    # 获取所有PNG文件
    png_files = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith('.png'):
                png_files.append(os.path.join(root, file))
    
    print(f"找到 {len(png_files)} 个PNG文件")
    
    if not png_files:
        print("❌ 没有找到PNG文件")
        return
    
    # 解析每个PNG文件名
    all_products = []
    
    for i, png_file in enumerate(png_files[:100], 1):  # 先处理前100个
        filename = os.path.basename(png_file)
        print(f"{i:3d}. 解析: {filename}")
        
        product_info = parse_png_filename(filename)
        
        if product_info.get('品名'):
            all_products.append(product_info)
            print(f"     ✓ {product_info['品名']} - {product_info.get('数量', 'N/A')}{product_info.get('单位', '')}")
        else:
            print(f"     ❌ 无法解析文件名格式")
    
    # 如果还有更多文件，批量处理
    if len(png_files) > 100:
        print(f"\n批量处理剩余 {len(png_files)-100} 个文件...")
        for png_file in png_files[100:]:
            filename = os.path.basename(png_file)
            product_info = parse_png_filename(filename)
            if product_info.get('品名'):
                all_products.append(product_info)
    
    # 导出到Excel
    if all_products:
        df = pd.DataFrame(all_products)
        
        # 重新排列列
        column_order = ['品名', '型号', '类别', '数量', '库存', '单位', '存放位置', '原始文件名']
        df = df[column_order]
        
        output_file = "PNG文件名产品清单.xlsx"
        df.to_excel(output_file, index=False)
        
        print(f"\n✅ 成功导出 {len(all_products)} 条记录到: {output_file}")
        print(f"   处理了 {len(png_files)} 个PNG文件中的 {len(all_products)} 个")
        
        print("\n📋 数据预览:")
        print(df.head(20).to_string(index=False))
        
        # 统计信息
        print(f"\n📊 统计信息:")
        print(f"总产品数: {len(all_products)}")
        
        if '数量' in df.columns:
            try:
                df['数量'] = pd.to_numeric(df['数量'], errors='coerce')
                total_qty = df['数量'].sum()
                print(f"总数量: {total_qty:.0f}")
            except:
                pass
        
        if '类别' in df.columns:
            categories = df['类别'].value_counts()
            print(f"\n📈 类别分布:")
            for cat, count in categories.head(10).items():
                print(f"  {cat}: {count}个")
            
            if len(categories) > 10:
                print(f"  还有其他 {len(categories)-10} 个类别")
        
        # 保存为CSV作为备份
        csv_file = output_file.replace('.xlsx', '.csv')
        df.to_csv(csv_file, index=False, encoding='utf-8-sig')
        print(f"\n💡 同时保存为CSV文件: {csv_file}")
        
    else:
        print("❌ 没有成功解析任何PNG文件名")

if __name__ == "__main__":
    main()