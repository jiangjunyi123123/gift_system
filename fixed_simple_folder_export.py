# fixed_simple_folder_export.py
import os
import pandas as pd
import re

def clean_excel_value(value):
    """清理Excel不允许的字符"""
    if not isinstance(value, str):
        return value
    
    # 移除Excel不允许的控制字符 (ASCII 0-31，除了换行和回车)
    # 0x00-0x1F 是控制字符，0x7F 是DEL，0x80-0x9F 是Windows控制字符
    cleaned = ''
    for char in value:
        code = ord(char)
        # 允许的字符：普通字符、换行(10)、回车(13)、制表符(9)
        if code >= 32 or code in [9, 10, 13]:
            cleaned += char
        else:
            cleaned += ' '  # 替换为空格
    
    # 移除其他可能的问题字符
    cleaned = cleaned.replace('\x00', ' ')  # NULL字符
    cleaned = cleaned.replace('\x08', ' ')  # 退格
    cleaned = cleaned.replace('\x1a', ' ')  # SUB
    
    # 移除开头和结尾的空白
    cleaned = cleaned.strip()
    
    return cleaned

def read_file_with_fallback(file_path):
    """用多种编码尝试读取文件"""
    encodings = ['utf-8', 'gbk', 'gb2312', 'utf-8-sig', 'latin-1']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read(), encoding
        except:
            continue
    
    # 如果所有编码都失败，使用二进制读取
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
            # 尝试解码为utf-8，忽略错误
            return content.decode('utf-8', errors='ignore'), 'utf-8 (with errors)'
    except:
        return '', 'unknown'

def parse_product_line(line):
    """解析单行产品信息"""
    result = {}
    
    # 清理行
    line = clean_excel_value(line).strip()
    if not line or len(line) < 3:
        return result
    
    # 移除可能的文件扩展名
    line = re.sub(r'\.(png|jpg|jpeg|gif|bmp)$', '', line, flags=re.IGNORECASE)
    
    # 尝试不同的解析方法
    
    # 方法1: 你的格式: 品名：Merci香槟；类别：盒子；型号：小号；库存：12pcs单位：盒；存放位置：WY4F-01-28
    if '；' in line:
        parts = line.split('；')
        for part in parts:
            if '：' in part:
                key_value = part.split('：', 1)
                if len(key_value) == 2:
                    key, value = key_value[0].strip(), clean_excel_value(key_value[1].strip())
                    map_product_field(key, value, result)
    
    # 方法2: 英文冒号格式
    elif ':' in line and '；' not in line:
        # 检查是否包含中文关键词
        chinese_keywords = ['品名', '型号', '类别', '库存', '存放位置', '单位']
        if any(keyword in line for keyword in chinese_keywords):
            # 可能是中英文混合格式
            parts = re.split(r'[:;]', line)
            for part in parts:
                part = clean_excel_value(part).strip()
                if not part:
                    continue
                
                # 查找键值对
                for keyword in chinese_keywords:
                    if keyword in part:
                        # 提取键值
                        key = keyword
                        value = part.replace(keyword, '').strip(' :;')
                        if value:
                            map_product_field(key, clean_excel_value(value), result)
                        break
        
        else:
            # 可能是简单格式
            if ':' in line:
                parts = line.split(':')
                if len(parts) >= 2:
                    # 假设第一部分是品名
                    result['品名'] = clean_excel_value(parts[0].strip())
                    # 其他部分可能是其他信息
                    if len(parts) > 1:
                        remaining = ':'.join(parts[1:]).strip()
                        remaining = clean_excel_value(remaining)
                        # 尝试提取数字作为库存
                        numbers = re.findall(r'\d+', remaining)
                        if numbers:
                            result['库存'] = numbers[0]
                            result['数量'] = numbers[0]
    
    # 方法3: 纯文本，尝试提取信息
    else:
        # 提取所有可能的产品信息
        patterns = [
            (r'(品名|名称)[:：]?\s*([^\s;，,]+)', '品名'),
            (r'(型号|规格)[:：]?\s*([^\s;，,]+)', '型号'),
            (r'(类别|分类)[:：]?\s*([^\s;，,]+)', '类别'),
            (r'(库存|数量)[:：]?\s*([^\s;，,]+)', '库存'),
            (r'(存放位置|位置)[:：]?\s*([^\s;，,]+)', '存放位置'),
            (r'(单位)[:：]?\s*([^\s;，,]+)', '单位'),
        ]
        
        for pattern, field in patterns:
            match = re.search(pattern, line)
            if match:
                result[field] = clean_excel_value(match.group(2).strip())
        
        # 如果没有匹配到模式，尝试简单解析
        if not result:
            # 按空格或标点分割
            items = re.split(r'[\s,，;；]+', line)
            items = [clean_excel_value(item.strip()) for item in items if item.strip()]
            
            if items:
                # 第一个非空项可能是品名
                result['品名'] = items[0]
                
                # 查找包含数字的项作为库存
                for item in items:
                    if re.search(r'\d+', item):
                        result['库存'] = item
                        numbers = re.findall(r'\d+', item)
                        if numbers:
                            result['数量'] = numbers[0]
                        break
    
    # 从库存字段提取单位
    if result.get('库存') and not result.get('单位'):
        stock = result['库存']
        if '盒' in stock:
            result['单位'] = '盒'
        elif '个' in stock or 'pcs' in stock.lower():
            result['单位'] = '个'
        elif '套' in stock:
            result['单位'] = '套'
        elif '箱' in stock:
            result['单位'] = '箱'
        elif '瓶' in stock:
            result['单位'] = '瓶'
        elif '袋' in stock:
            result['单位'] = '袋'
    
    # 如果没有提取到单位，给个默认值
    if result.get('库存') and not result.get('单位'):
        result['单位'] = '个'
    
    # 清理存放位置
    if result.get('存放位置'):
        result['存放位置'] = re.sub(r'\.(png|jpg|jpeg|gif|bmp|txt|csv)$', '', 
                                  result['存放位置'], flags=re.IGNORECASE)
        result['存放位置'] = clean_excel_value(result['存放位置'])
    
    # 清理所有值
    for key in list(result.keys()):
        if isinstance(result[key], str):
            result[key] = clean_excel_value(result[key]).strip()
    
    return result

def map_product_field(key, value, result):
    """映射字段名"""
    key = clean_excel_value(key)
    value = clean_excel_value(value)
    
    if '品名' in key or '名称' in key:
        result['品名'] = value
    elif '型号' in key or '规格' in key:
        result['型号'] = value
    elif '类别' in key or '分类' in key:
        result['类别'] = value
    elif '库存' in key or '数量' in key:
        result['库存'] = value
        # 提取数字
        numbers = re.findall(r'\d+', value)
        if numbers:
            result['数量'] = numbers[0]
    elif '存放位置' in key or '位置' in key:
        result['存放位置'] = value
    elif '单位' in key:
        result['单位'] = value

def process_folder(folder_path):
    """处理整个文件夹"""
    all_products = []
    
    print(f"📂 正在处理文件夹: {folder_path}")
    
    if not os.path.exists(folder_path):
        print(f"❌ 文件夹不存在: {folder_path}")
        return []
    
    # 处理文件
    processed_count = 0
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            
            # 跳过非文本文件和大文件
            ext = os.path.splitext(file)[1].lower()
            if ext in ['.exe', '.dll', '.zip', '.rar', '.7z', '.iso', '.img']:
                continue
            
            try:
                file_size = os.path.getsize(file_path)
                if file_size > 10 * 1024 * 1024:  # 大于10MB
                    continue
            except:
                continue
            
            print(f"  📄 处理: {file}")
            
            try:
                # 读取文件
                content, encoding = read_file_with_fallback(file_path)
                
                if not content.strip():
                    continue
                
                # 按行处理
                lines = content.split('\n')
                products_from_file = 0
                
                for line_num, line in enumerate(lines, 1):
                    line = clean_excel_value(line).strip()
                    if line and len(line) > 2:
                        product_info = parse_product_line(line)
                        if product_info and '品名' in product_info:
                            product_info['来源文件'] = clean_excel_value(file)
                            product_info['行号'] = line_num
                            product_info['文件路径'] = clean_excel_value(os.path.relpath(file_path, folder_path))
                            all_products.append(product_info)
                            products_from_file += 1
                
                if products_from_file > 0:
                    print(f"    ✓ 提取到 {products_from_file} 个产品")
                    processed_count += 1
            
            except Exception as e:
                print(f"    ❌ 处理失败: {str(e)[:50]}...")
    
    print(f"\n✅ 处理完成，共处理 {processed_count} 个文件，提取 {len(all_products)} 个产品")
    return all_products

def export_to_excel_safely(products, folder_path):
    """安全地导出到Excel，处理特殊字符"""
    if not products:
        print("❌ 没有数据可导出")
        return False
    
    try:
        # 转换为DataFrame
        df = pd.DataFrame(products)
        
        # 清理所有字符串列
        for column in df.columns:
            if df[column].dtype == object:  # 字符串类型
                df[column] = df[column].apply(lambda x: clean_excel_value(str(x)) if pd.notna(x) else x)
        
        # 定义所需的列顺序
        required_columns = ['品名', '型号', '类别', '数量', '库存', '单位', '存放位置']
        
        # 确保所有必需列都存在
        for col in required_columns:
            if col not in df.columns:
                df[col] = ''
        
        # 重新排列列
        other_columns = [col for col in df.columns if col not in required_columns]
        df = df[required_columns + other_columns]
        
        # 生成输出文件名
        folder_name = os.path.basename(folder_path)
        safe_name = re.sub(r'[<>:"/\\|?*]', '_', folder_name)
        output_file = f"{safe_name}_产品清单.xlsx"
        
        # 保存到Excel - 使用更安全的引擎选项
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='产品清单')
            
            # 获取工作簿和工作表以进行额外格式化
            workbook = writer.book
            worksheet = writer.sheets['产品清单']
            
            # 调整列宽
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)  # 最大宽度50
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"✅ 成功导出 {len(products)} 条记录到: {os.path.abspath(output_file)}")
        
        # 显示数据预览
        print("\n📋 数据预览 (前10行):")
        preview_cols = [col for col in required_columns if col in df.columns and df[col].notna().any()]
        print(df[preview_cols].head(10).to_string(index=False))
        
        # 统计信息
        print(f"\n📊 统计信息:")
        print(f"总产品数: {len(products)}")
        
        if '数量' in df.columns and df['数量'].notna().any():
            try:
                df['数量'] = pd.to_numeric(df['数量'], errors='coerce')
                total_qty = df['数量'].sum()
                print(f"总数量: {total_qty:.0f}")
            except:
                pass
        
        if '品名' in df.columns:
            unique_names = df['品名'].nunique()
            print(f"唯一产品名称: {unique_names}")
        
        if '来源文件' in df.columns:
            unique_files = df['来源文件'].nunique()
            print(f"来源文件数: {unique_files}")
        
        return True
        
    except Exception as e:
        print(f"❌ 导出Excel时出错: {str(e)}")
        
        # 尝试保存为CSV作为备选
        try:
            csv_file = output_file.replace('.xlsx', '.csv')
            df.to_csv(csv_file, index=False, encoding='utf-8-sig')
            print(f"✅ 已保存为CSV文件: {csv_file}")
            return True
        except:
            print("❌ 也无法保存为CSV文件")
            return False

def export_to_multiple_excel_files(products, folder_path, max_rows=1000000):
    """将数据分割为多个Excel文件（每个文件最多100万行）"""
    if not products:
        print("❌ 没有数据可导出")
        return False
    
    try:
        # 转换为DataFrame
        df = pd.DataFrame(products)
        
        # 清理所有字符串列
        for column in df.columns:
            if df[column].dtype == object:
                df[column] = df[column].apply(lambda x: clean_excel_value(str(x)) if pd.notna(x) else x)
        
        # 定义所需的列顺序
        required_columns = ['品名', '型号', '类别', '数量', '库存', '单位', '存放位置']
        
        # 确保所有必需列都存在
        for col in required_columns:
            if col not in df.columns:
                df[col] = ''
        
        # 重新排列列
        other_columns = [col for col in df.columns if col not in required_columns]
        df = df[required_columns + other_columns]
        
        # 生成基础文件名
        folder_name = os.path.basename(folder_path)
        safe_name = re.sub(r'[<>:"/\\|?*]', '_', folder_name)
        
        # 如果数据量太大，分割为多个文件
        total_rows = len(df)
        if total_rows <= max_rows:
            # 单个文件
            output_file = f"{safe_name}_产品清单.xlsx"
            
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='产品清单')
                
                # 调整列宽
                workbook = writer.book
                worksheet = writer.sheets['产品清单']
                
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            print(f"✅ 成功导出 {total_rows} 条记录到单个文件: {os.path.abspath(output_file)}")
            
        else:
            # 多个文件
            num_files = (total_rows + max_rows - 1) // max_rows  # 向上取整
            
            for i in range(num_files):
                start_idx = i * max_rows
                end_idx = min((i + 1) * max_rows, total_rows)
                
                df_part = df.iloc[start_idx:end_idx]
                output_file = f"{safe_name}_产品清单_部分{i+1}_of_{num_files}.xlsx"
                
                with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                    df_part.to_excel(writer, index=False, sheet_name='产品清单')
                    
                    # 调整列宽
                    workbook = writer.book
                    worksheet = writer.sheets['产品清单']
                    
                    for column in worksheet.columns:
                        max_length = 0
                        column_letter = column[0].column_letter
                        for cell in column:
                            try:
                                if len(str(cell.value)) > max_length:
                                    max_length = len(str(cell.value))
                            except:
                                pass
                        adjusted_width = min(max_length + 2, 50)
                        worksheet.column_dimensions[column_letter].width = adjusted_width
                
                print(f"✅ 导出部分 {i+1}/{num_files}: {len(df_part)} 条记录 -> {output_file}")
        
        # 显示统计信息
        print(f"\n📊 统计信息:")
        print(f"总产品数: {total_rows}")
        
        if '数量' in df.columns and df['数量'].notna().any():
            try:
                df['数量'] = pd.to_numeric(df['数量'], errors='coerce')
                total_qty = df['数量'].sum()
                print(f"总数量: {total_qty:.0f}")
            except:
                pass
        
        if '品名' in df.columns:
            unique_names = df['品名'].nunique()
            print(f"唯一产品名称: {unique_names}")
        
        if '来源文件' in df.columns:
            unique_files = df['来源文件'].nunique()
            print(f"来源文件数: {unique_files}")
        
        return True
        
    except Exception as e:
        print(f"❌ 导出Excel时出错: {str(e)}")
        
        # 尝试保存为CSV
        try:
            csv_file = f"{safe_name}_产品清单.csv"
            df.to_csv(csv_file, index=False, encoding='utf-8-sig')
            print(f"✅ 已保存为CSV文件: {csv_file}")
            return True
        except:
            # 尝试保存部分数据
            try:
                sample_file = f"{safe_name}_产品清单_样本.xlsx"
                df_sample = df.head(1000)  # 保存前1000行作为样本
                df_sample.to_excel(sample_file, index=False)
                print(f"✅ 已保存样本数据 (1000行) 到: {sample_file}")
            except:
                print("❌ 无法保存任何格式的文件")
            
            return False

def main():
    print("=" * 60)
    print("产品信息提取工具 - 修复版")
    print("=" * 60)
    
    # 你的文件夹路径
    folder_path = r"C:\Users\Administrator\Downloads\25年国庆4F登记的礼盒品类数量"
    
    # 处理文件夹
    products = process_folder(folder_path)
    
    if products:
        # 导出到Excel（使用安全版本）
        success = export_to_multiple_excel_files(products, folder_path, max_rows=1000000)
        
        if not success:
            print("\n⚠️ 尝试替代方案...")
            
            # 尝试只保存前10000行
            if len(products) > 10000:
                print(f"数据量太大 ({len(products)} 行)，尝试保存前10000行...")
                products_sample = products[:10000]
                success = export_to_excel_safely(products_sample, folder_path)
                
                if success:
                    print(f"\n💡 完整数据有 {len(products)} 行，已保存前10000行")
                    print("如需完整数据，请考虑分割处理或使用数据库存储")
    
    else:
        print("❌ 没有提取到产品信息")

if __name__ == "__main__":
    main()