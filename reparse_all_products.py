# reparse_all_products.py
import pandas as pd
import re

def parse_filename_completely(filename):
    """完整解析文件名"""
    # 移除.png扩展名
    name_without_ext = filename.replace('.png', '')
    
    result = {
        '原始文件名': filename,
        '品名': '',
        '型号': '',
        '类别': '',
        '库存': '',
        '数量': '',
        '单位': '',
        '存放位置': '',
        '解析状态': '成功'
    }
    
    try:
        # 按分号分割
        parts = [p.strip() for p in name_without_ext.split('；') if p.strip()]
        
        for part in parts:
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
                elif key == '存放位置':
                    result['存放位置'] = value
        
        # 如果库存和存放位置在同一部分（有些文件格式不规范）
        if result['库存'] and '存放位置' in result['库存']:
            # 尝试分离
            stock_part = result['库存']
            if '存放位置' in stock_part:
                parts = stock_part.split('存放位置')
                if len(parts) == 2:
                    result['库存'] = parts[0].strip()
                    result['存放位置'] = '存放位置' + parts[1].strip()
        
        # 清理存放位置
        if result['存放位置']:
            result['存放位置'] = re.sub(r'存放位置[:：]\s*', '', result['存放位置'])
        
        # 从库存中提取数量和单位
        if result['库存']:
            # 提取数字
            numbers = re.findall(r'\d+', result['库存'])
            if numbers:
                result['数量'] = numbers[0]
            
            # 提取单位
            if '单位：盒' in result['库存'] or '盒' in result['库存']:
                result['单位'] = '盒'
            elif '单位：个' in result['库存'] or '个' in result['库存']:
                result['单位'] = '个'
            elif '单位：套' in result['库存'] or '套' in result['库存']:
                result['单位'] = '套'
            elif '单位：箱' in result['库存'] or '箱' in result['库存']:
                result['单位'] = '箱'
            elif '单位：瓶' in result['库存'] or '瓶' in result['库存']:
                result['单位'] = '瓶'
            elif 'pcs' in result['库存'].lower():
                result['单位'] = '个'
            else:
                result['单位'] = '个'
        
        # 清理库存字段
        if result['库存']:
            # 移除"单位：X"部分
            result['库存'] = re.sub(r'单位[:：]\s*[盒个套箱瓶]', '', result['库存'])
            result['库存'] = result['库存'].strip()
        
        # 检查是否成功解析
        if not result['品名']:
            result['解析状态'] = '失败：缺少品名'
        elif not result['型号']:
            result['解析状态'] = '警告：缺少型号'
        elif not result['数量']:
            result['解析状态'] = '警告：缺少数量'
    
    except Exception as e:
        result['解析状态'] = f'失败：{str(e)}'
    
    return result

def main():
    # 读取原始文件
    input_file = "PNG文件名产品清单.xlsx"
    df = pd.read_excel(input_file)
    
    print(f"📊 开始重新解析 {len(df)} 个产品")
    print("-" * 60)
    
    # 重新解析所有产品
    all_products = []
    success_count = 0
    warning_count = 0
    fail_count = 0
    
    for idx, filename in enumerate(df['原始文件名'], 1):
        print(f"{idx:4d}. 解析: {filename[:50]}...")
        
        product_info = parse_filename_completely(filename)
        
        if '成功' in product_info['解析状态']:
            success_count += 1
            status_symbol = '✓'
        elif '警告' in product_info['解析状态']:
            warning_count += 1
            status_symbol = '⚠'
        else:
            fail_count += 1
            status_symbol = '✗'
        
        print(f"     {status_symbol} {product_info['品名'][:20] if product_info['品名'] else '无品名'} - {product_info['解析状态']}")
        
        all_products.append(product_info)
    
    print(f"\n📈 解析结果:")
    print(f"  ✓ 成功: {success_count}")
    print(f"  ⚠ 警告: {warning_count}")
    print(f"  ✗ 失败: {fail_count}")
    
    # 创建DataFrame
    df_new = pd.DataFrame(all_products)
    
    # 重新排列列
    column_order = ['品名', '型号', '类别', '数量', '库存', '单位', '存放位置', '原始文件名', '解析状态']
    df_new = df_new[column_order]
    
    # 保存新文件
    output_file = "产品清单_重新解析.xlsx"
    df_new.to_excel(output_file, index=False)
    
    print(f"\n✅ 已保存重新解析的数据到: {output_file}")
    
    # 显示数据示例
    print("\n📋 数据示例 (前10行):")
    print(df_new[['品名', '型号', '数量', '单位', '存放位置']].head(10).to_string(index=False))
    
    # 分析存放位置
    print(f"\n📍 存放位置分析:")
    locations = df_new['存放位置'].value_counts().head(15)
    for location, count in locations.items():
        if pd.notna(location):
            # 计算该位置的库存总量
            location_df = df_new[df_new['存放位置'] == location]
            total_qty = pd.to_numeric(location_df['数量'], errors='coerce').sum()
            print(f"  {location}: {count}种产品，总量约{total_qty:.0f}{location_df['单位'].iloc[0] if len(location_df) > 0 else ''}")
    
    # 生成汇总报告
    print(f"\n📊 汇总报告:")
    print(f"1. 产品总数: {len(df_new)}")
    
    total_qty_all = pd.to_numeric(df_new['数量'], errors='coerce').sum()
    print(f"2. 库存总量: {total_qty_all:.0f}")
    
    unique_categories = df_new['类别'].nunique()
    print(f"3. 类别数量: {unique_categories}")
    
    main_categories = df_new['类别'].value_counts().head(5)
    print(f"4. 主要类别:")
    for cat, count in main_categories.items():
        if pd.notna(cat):
            print(f"   - {cat}: {count}种产品")
    
    # 保存为CSV格式（兼容性更好）
    csv_file = output_file.replace('.xlsx', '.csv')
    df_new.to_csv(csv_file, index=False, encoding='utf-8-sig')
    print(f"\n💡 同时保存为CSV格式: {csv_file}")

if __name__ == "__main__":
    main()