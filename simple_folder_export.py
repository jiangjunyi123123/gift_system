# simple_folder_export.py
import os
import pandas as pd
import re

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
    line = line.strip()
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
                    key, value = key_value[0].strip(), key_value[1].strip()
                    map_product_field(key, value, result)
    
    # 方法2: 英文冒号格式
    elif ':' in line and '；' not in line:
        # 检查是否包含中文关键词
        chinese_keywords = ['品名', '型号', '类别', '库存', '存放位置', '单位']
        if any(keyword in line for keyword in chinese_keywords):
            # 可能是中英文混合格式
            parts = re.split(r'[:;]', line)
            for part in parts:
                part = part.strip()
                if not part:
                    continue
                
                # 查找键值对
                for keyword in chinese_keywords:
                    if keyword in part:
                        # 提取键值
                        key = keyword
                        value = part.replace(keyword, '').strip(' :;')
                        if value:
                            map_product_field(key, value, result)
                        break
        
        else:
            # 可能是简单格式
            if ':' in line:
                parts = line.split(':')
                if len(parts) >= 2:
                    # 假设第一部分是品名
                    result['品名'] = parts[0].strip()
                    # 其他部分可能是其他信息
                    if len(parts) > 1:
                        remaining = ':'.join(parts[1:]).strip()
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
                result[field] = match.group(2).strip()
        
        # 如果没有匹配到模式，尝试简单解析
        if not result:
            # 按空格或标点分割
            items = re.split(r'[\s,，;；]+', line)
            items = [item.strip() for item in items if item.strip()]
            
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
    
    return result

def map_product_field(key, value, result):
    """映射字段名"""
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
        
        # 尝试在Downloads中查找
        downloads_path = os.path.join(os.path.expanduser('~'), 'Downloads')
        print(f"🔍 在Downloads文件夹中查找...")
        
        found_folders = []
        for item in os.listdir(downloads_path):
            item_path = os.path.join(downloads_path, item)
            if os.path.isdir(item_path):
                if '国庆' in item or '礼盒' in item or '4F' in item:
                    found_folders.append(item_path)
        
        if found_folders:
            print("找到以下可能相关的文件夹:")
            for i, folder in enumerate(found_folders, 1):
                print(f"  {i}. {folder}")
            
            choice = input("请选择文件夹编号 (或输入0取消): ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(found_folders):
                folder_path = found_folders[int(choice)-1]
                print(f"✓ 选择文件夹: {folder_path}")
            else:
                print("❌ 取消操作")
                return []
        else:
            print("❌ 未找到相关文件夹")
            return []
    
    # 列出文件夹内容
    print("\n📁 文件夹内容:")
    try:
        items = os.listdir(folder_path)
        file_count = 0
        dir_count = 0
        
        for item in items[:20]:  # 只显示前20个
            item_path = os.path.join(folder_path, item)
            if os.path.isdir(item_path):
                print(f"  📂 {item}/")
                dir_count += 1
            else:
                print(f"  📄 {item}")
                file_count += 1
        
        if len(items) > 20:
            print(f"  ... 还有 {len(items)-20} 个文件/文件夹")
        
        print(f"\n总计: {file_count} 个文件, {dir_count} 个文件夹")
    
    except Exception as e:
        print(f"❌ 无法列出文件夹内容: {str(e)}")
        return []
    
    # 询问要处理的文件类型
    print("\n🎯 请选择要处理的文件类型:")
    print("1. 所有文本文件 (.txt, .csv, .md, .log)")
    print("2. 所有文件")
    print("3. 手动选择文件")
    
    choice = input("请选择 (1-3): ").strip()
    
    file_extensions = []
    if choice == '1':
        file_extensions = ['.txt', '.csv', '.md', '.log', '.ini', '.cfg']
    elif choice == '2':
        file_extensions = None  # 所有文件
    elif choice == '3':
        # 让用户输入文件扩展名
        extensions = input("请输入文件扩展名 (用逗号分隔，如 .txt,.csv): ").strip()
        file_extensions = [ext.strip() for ext in extensions.split(',') if ext.strip()]
    else:
        print("❌ 无效选择")
        return []
    
    # 处理文件
    processed_count = 0
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            
            # 检查文件扩展名
            if file_extensions is not None:
                ext = os.path.splitext(file)[1].lower()
                if ext not in file_extensions:
                    continue
            
            # 检查文件大小（跳过太大的文件）
            try:
                file_size = os.path.getsize(file_path)
                if file_size > 10 * 1024 * 1024:  # 大于10MB
                    print(f"  ⚠️  跳过大文件: {file} ({file_size/1024/1024:.1f}MB)")
                    continue
            except:
                pass
            
            print(f"  📄 处理: {file}")
            
            try:
                # 读取文件
                content, encoding = read_file_with_fallback(file_path)
                
                if not content.strip():
                    print(f"    ⚠️  文件为空或无法读取")
                    continue
                
                # 按行处理
                lines = content.split('\n')
                products_from_file = 0
                
                for line_num, line in enumerate(lines, 1):
                    line = line.strip()
                    if line and len(line) > 2:  # 只处理有内容的行
                        product_info = parse_product_line(line)
                        if product_info and '品名' in product_info:
                            product_info['来源文件'] = file
                            product_info['行号'] = line_num
                            product_info['文件路径'] = os.path.relpath(file_path, folder_path)
                            all_products.append(product_info)
                            products_from_file += 1
                
                if products_from_file > 0:
                    print(f"    ✓ 提取到 {products_from_file} 个产品")
                    processed_count += 1
                else:
                    print(f"    ⚠️  未提取到产品信息")
            
            except Exception as e:
                print(f"    ❌ 处理失败: {str(e)[:50]}...")
    
    print(f"\n✅ 处理完成，共处理 {processed_count} 个文件，提取 {len(all_products)} 个产品")
    return all_products

def export_to_excel(products, folder_path):
    """导出到Excel"""
    if not products:
        print("❌ 没有数据可导出")
        return False
    
    # 转换为DataFrame
    df = pd.DataFrame(products)
    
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
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', folder_name)  # 移除非法字符
    output_file = f"{safe_name}_产品清单.xlsx"
    
    # 保存到Excel
    df.to_excel(output_file, index=False)
    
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

def main():
    print("=" * 60)
    print("产品信息提取工具 - 简化版")
    print("=" * 60)
    
    # 你的文件夹路径
    folder_path = r"C:\Users\Administrator\Downloads\25年国庆4F登记的礼盒品类数量"
    
    # 处理文件夹
    products = process_folder(folder_path)
    
    if products:
        # 导出到Excel
        export_to_excel(products, folder_path)
    else:
        print("❌ 没有提取到产品信息")

if __name__ == "__main__":
    main()