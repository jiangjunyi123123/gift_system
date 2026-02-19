# sales/management/commands/debug_import_deep.py
import pandas as pd
from django.core.management.base import BaseCommand
from sales.models import Product

class Command(BaseCommand):
    help = '深度调试导入问题'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        
        df = pd.read_excel(excel_file)
        
        # 重点分析前20个失败的行
        self.analyze_failed_rows(df)

    def analyze_failed_rows(self, df):
        """详细分析失败的行"""
        self.stdout.write('🔍 详细分析失败的行...')
        
        failed_samples = []
        
        for index, row in df.iterrows():
            if len(failed_samples) >= 20:  # 只分析前20个
                break
                
            row_num = index + 2
            debug_info = self.debug_row_processing(row, row_num)
            
            if debug_info['status'] == 'failed':
                failed_samples.append(debug_info)
        
        # 输出详细分析
        self.stdout.write(f'\n📋 分析了 {len(failed_samples)} 个失败样本:')
        
        for sample in failed_samples:
            self.stdout.write(f'\n❌ 第{sample["row"]}行失败分析:')
            self.stdout.write(f'   商品: {sample["product_name"]}')
            self.stdout.write(f'   货号: {sample["product_code"]}')
            self.stdout.write(f'   规格: {sample["specification"]}')
            self.stdout.write(f'   价格: {sample["price_value"]} -> {sample["price_fixed"]}')
            self.stdout.write(f'   错误: {sample["error"]}')
            self.stdout.write(f'   存在数据库中: {sample["exists_in_db"]}')

    def debug_row_processing(self, row, row_num):
        """调试单行处理过程"""
        try:
            # 获取基础数据
            product_code = row.get('货号')
            product_name = row.get('产品名称')
            specification = str(row.get('规格', '')).strip()
            
            # 检查必要字段
            if pd.isna(product_code) or not str(product_code).strip():
                return {
                    'status': 'failed',
                    'row': row_num,
                    'product_name': str(product_name) if not pd.isna(product_name) else '未知',
                    'product_code': '空',
                    'specification': specification,
                    'price_value': row.get('标准售价'),
                    'price_fixed': '未处理',
                    'error': '货号为空',
                    'exists_in_db': False
                }
            
            product_code = str(product_code).strip()
            
            if pd.isna(product_name) or not str(product_name).strip():
                return {
                    'status': 'failed', 
                    'row': row_num,
                    'product_name': '空',
                    'product_code': product_code,
                    'specification': specification,
                    'price_value': row.get('标准售价'),
                    'price_fixed': '未处理',
                    'error': '产品名称为空',
                    'exists_in_db': False
                }
            
            product_name = str(product_name).strip()
            
            # 检查价格
            price_value = row.get('标准售价')
            if pd.isna(price_value):
                return {
                    'status': 'failed',
                    'row': row_num,
                    'product_name': product_name,
                    'product_code': product_code,
                    'specification': specification,
                    'price_value': '空',
                    'price_fixed': '未处理',
                    'error': '价格为空',
                    'exists_in_db': False
                }
            
            # 修复价格
            try:
                if isinstance(price_value, str):
                    price_value = price_value.replace(',', '')
                price_fixed = float(price_value)
            except (ValueError, TypeError) as e:
                return {
                    'status': 'failed',
                    'row': row_num,
                    'product_name': product_name,
                    'product_code': product_code,
                    'specification': specification,
                    'price_value': price_value,
                    'price_fixed': f'修复失败: {e}',
                    'error': '价格转换失败',
                    'exists_in_db': False
                }
            
            # 检查是否在数据库中
            exists = Product.objects.filter(
                product_code=product_code,
                specification=specification
            ).exists()
            
            if not exists:
                return {
                    'status': 'failed',
                    'row': row_num,
                    'product_name': product_name,
                    'product_code': product_code,
                    'specification': specification,
                    'price_value': price_value,
                    'price_fixed': price_fixed,
                    'error': '商品不在数据库中',
                    'exists_in_db': False
                }
            
            return {
                'status': 'success',
                'row': row_num,
                'product_name': product_name,
                'exists_in_db': True
            }
            
        except Exception as e:
            return {
                'status': 'failed',
                'row': row_num,
                'product_name': '解析失败',
                'product_code': '解析失败',
                'specification': '解析失败',
                'price_value': '解析失败',
                'price_fixed': '解析失败',
                'error': f'处理异常: {e}',
                'exists_in_db': False
            }