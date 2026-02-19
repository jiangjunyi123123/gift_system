import os
import pytesseract
from PIL import Image
import pandas as pd
from django.core.management.base import BaseCommand
from django.conf import settings
import re

class Command(BaseCommand):
    help = '从图片中提取产品信息并导出到Excel'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--image-dir',
            type=str,
            default='./media/product_images/',
            help='图片目录路径'
        )
        parser.add_argument(
            '--output',
            type=str,
            default='产品库存导出.xlsx',
            help='输出Excel文件名'
        )
    
    def extract_text_from_image(self, image_path):
        """从图片中提取文字"""
        try:
            img = Image.open(image_path)
            # 支持中文识别
            text = pytesseract.image_to_string(img, lang='chi_sim+eng')
            return text
        except Exception as e:
            self.stderr.write(f"读取图片失败 {image_path}: {str(e)}")
            return ""
    
    def parse_product_info(self, text, filename):
        """解析产品信息"""
        # 初始化数据
        data = {
            '图片文件名': filename,
            '品名': '',
            '型号': '',
            '库存': '',
            '存放位置': '',
            '类别': '',
            '单位': ''
        }
        
        lines = text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # 处理不同的分隔符
            if '：' in line:
                key, value = line.split('：', 1)
            elif ':' in line:
                key, value = line.split(':', 1)
            else:
                # 如果没有分隔符，可能是品名
                if not data['品名']:
                    data['品名'] = line
                continue
            
            key = key.strip()
            value = value.strip()
            
            # 根据关键词匹配
            if '品名' in key or '名称' in key:
                data['品名'] = value
            elif '型号' in key:
                data['型号'] = value
            elif '库存' in key:
                # 提取数字
                numbers = re.findall(r'\d+', value)
                if numbers:
                    data['库存'] = numbers[0]
            elif '存放位置' in key or '位置' in key:
                data['存放位置'] = value
            elif '类别' in key:
                data['类别'] = value
            elif '单位' in key:
                data['单位'] = value
        
        return data
    
    def handle(self, *args, **options):
        image_dir = options['image_dir']
        output_file = options['output']
        
        # 检查目录是否存在
        if not os.path.exists(image_dir):
            self.stderr.write(f"目录不存在: {image_dir}")
            return
        
        # 查找所有图片文件
        image_extensions = ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']
        image_files = []
        
        for file in os.listdir(image_dir):
            if any(file.lower().endswith(ext) for ext in image_extensions):
                image_files.append(os.path.join(image_dir, file))
        
        self.stdout.write(f"找到 {len(image_files)} 个图片文件")
        
        # 处理每个图片文件
        all_products = []
        
        for image_path in image_files:
            filename = os.path.basename(image_path)
            self.stdout.write(f"处理: {filename}")
            
            # 提取文字
            text = self.extract_text_from_image(image_path)
            
            if text:
                # 解析产品信息
                product_info = self.parse_product_info(text, filename)
                all_products.append(product_info)
                
                # 显示提取的内容
                self.stdout.write(f"提取的内容:\n{text}")
                self.stdout.write("-" * 50)
            else:
                self.stderr.write(f"无法从 {filename} 提取文字")
        
        # 导出到Excel
        if all_products:
            df = pd.DataFrame(all_products)
            df.to_excel(output_file, index=False)
            self.stdout.write(self.style.SUCCESS(
                f"成功导出 {len(all_products)} 条记录到 {output_file}"
            ))
            
            # 显示预览
            self.stdout.write("\n数据预览:")
            print(df.head())
        else:
            self.stderr.write("没有提取到任何数据")
