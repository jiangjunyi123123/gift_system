# sales/management/commands/final_force_import.py
import pandas as pd
from django.core.management.base import BaseCommand
from categories.models import Category
from sales.models import Product
from django.db import transaction

class Command(BaseCommand):
    help = '终极强制导入 - 绕过所有检查'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')
        parser.add_argument(
            '--clear-all',
            action='store_true',
            help='先清空所有商品',
        )

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        clear_all = options['clear_all']
        
        if clear_all:
            self.stdout.write('🗑️  清空所有商品...')
            Product.objects.all().delete()
            self.stdout.write('✅ 已清空所有商品')
        
        df = pd.read_excel(excel_file)
        
        self.stdout.write(f'📊 开始导入 {len(df)} 行数据...')
        
        success_count = 0
        error_count = 0
        
        # 使用事务确保数据一致性
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    row_num = index + 2
                    
                    # 强制创建商品，不检查是否存在
                    result = self.force_create_product(row, row_num)
                    
                    if result['status'] == 'success':
                        success_count += 1
                        action = result['action']
                        self.stdout.write(f'✅ 第{row_num}行 {action}: {result["product_name"]}')
                    else:
                        error_count += 1
                        self.stdout.write(f'❌ 第{row_num}行失败: {result["error"]}')
                        
                except Exception as e:
                    error_count += 1
                    self.stdout.write(f'💥 第{row_num}行异常: {e}')
        
        # 最终统计
        total_in_db = Product.objects.count()
        self.stdout.write(f'\n📈 最终统计:')
        self.stdout.write(f'   Excel行数: {len(df)}')
        self.stdout.write(f'   成功处理: {success_count}')
        self.stdout.write(f'   失败数量: {error_count}')
        self.stdout.write(f'   数据库中商品总数: {total_in_db}')
        
        if total_in_db == len(df):
            self.stdout.write(self.style.SUCCESS('🎉 完美！所有商品都已导入'))
        else:
            self.stdout.write(self.style.WARNING(f'⚠️  还有 {len(df) - total_in_db} 个商品未导入'))

    def force_create_product(self, row, row_num):
        """强制创建商品，不进行存在性检查"""
        try:
            # 获取基础数据
            product_code = str(row.get('货号', '')).strip()
            product_name = str(row.get('产品名称', '')).strip()
            specification = str(row.get('规格', '')).strip()
            
            # 验证必要字段
            if not product_code:
                return {'status': 'failed', 'error': '货号为空'}
            if not product_name:
                return {'status': 'failed', 'error': '产品名称为空'}
            
            # 处理价格
            price_value = row.get('标准售价')
            try:
                if isinstance(price_value, str):
                    price_value = price_value.replace(',', '')
                price = float(price_value) if not pd.isna(price_value) else 0.0
            except:
                price = 0.0
            
            # 处理分类
            category_name = str(row.get('类别', '')).strip()
            category = None
            if category_name:
                category, _ = Category.objects.get_or_create(
                    name=category_name,
                    defaults={'description': category_name, 'is_active': True}
                )
            
            # 处理库存
            stock_value = row.get('库存数')
            try:
                stock_quantity = int(float(stock_value)) if not pd.isna(stock_value) else 0
            except:
                stock_quantity = 0
            
            # 准备商品数据
            product_data = {
                'brand': str(row.get('品牌', '')).strip(),
                'category': category,
                'product_code': product_code,
                'name': product_name,
                'specification': specification,
                'unit': str(row.get('单位', '')).strip() or '个',
                'price': price,
                'stock_quantity': stock_quantity,
                'description': str(row.get('描述', '')).strip(),
                'notes': str(row.get('备注', '')).strip(),
                'is_active': True
            }
            
            # 直接使用 update_or_create，让Django处理存在性检查
            product, created = Product.objects.update_or_create(
                product_code=product_code,
                specification=specification,
                defaults=product_data
            )
            
            action = '创建' if created else '更新'
            
            return {
                'status': 'success',
                'action': action,
                'product_name': product_name
            }
            
        except Exception as e:
            return {
                'status': 'failed',
                'error': f'创建失败: {str(e)}'
            }