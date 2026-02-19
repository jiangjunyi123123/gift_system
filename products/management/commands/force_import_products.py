# sales/management/commands/force_import_products.py
import pandas as pd
from django.core.management.base import BaseCommand
from categories.models import Category
from sales.models import Product

class Command(BaseCommand):
    help = '强制导入所有商品，忽略数据问题'

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help='Excel文件路径')

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        
        # 先清空所有商品
        Product.objects.all().delete()
        self.stdout.write('🗑️  已清空所有商品')
        
        df = pd.read_excel(excel_file)
        imported_count = 0
        error_count = 0
        
        for index, row in df.iterrows():
            try:
                row_num = index + 2
                
                # 强制处理每一行数据
                product_data = self.force_process_row(row)
                
                # 创建商品
                Product.objects.create(**product_data)
                imported_count += 1
                
                if imported_count % 100 == 0:
                    self.stdout.write(f'⏳ 已导入 {imported_count} 个商品...')
                
            except Exception as e:
                error_count += 1
                self.stdout.write(f'❌ 第{row_num}行失败: {e}')
        
        self.stdout.write(self.style.SUCCESS(
            f'🎉 强制导入完成! 成功: {imported_count}, 错误: {error_count}'
        ))

    def force_process_row(self, row):
        """强制处理单行数据，为所有字段提供默认值"""
        # 处理货号 - 如果没有就生成
        product_code = self.get_value(row, ['货号', '商品编码', '编码'])
        if not product_code or pd.isna(product_code):
            product_code = f'MISSING_CODE_{pd.Timestamp.now().strftime("%H%M%S")}'
        
        # 处理产品名称 - 如果没有就使用货号
        product_name = self.get_value(row, ['产品名称', '商品名称', '名称'])
        if not product_name or pd.isna(product_name):
            product_name = f'未命名商品_{product_code}'
        
        # 处理分类
        category_name = self.get_value(row, ['类别', '产品小类', '分类'])
        category = None
        if category_name and not pd.isna(category_name):
            category, _ = Category.objects.get_or_create(
                name=str(category_name),
                defaults={'description': str(category_name), 'is_active': True}
            )
        
        # 强制处理价格
        price_value = self.get_value(row, ['标准售价', '售价', '价格'])
        try:
            price = float(price_value) if price_value and not pd.isna(price_value) else 0.0
        except:
            price = 0.0
        
        # 强制处理库存
        stock_value = self.get_value(row, ['库存数', '库存数量', '库存'])
        try:
            stock = int(float(stock_value)) if stock_value and not pd.isna(stock_value) else 0
        except:
            stock = 0
        
        return {
            'brand': self.get_value(row, ['品牌', 'Brand']) or '',
            'category': category,
            'product_code': str(product_code),
            'name': str(product_name),
            'specification': self.get_value(row, ['规格', '规格说明']) or '',
            'unit': self.get_value(row, ['单位', '计量单位']) or '个',
            'price': price,
            'stock_quantity': stock,
            'description': self.get_value(row, ['描述', '商品描述']) or '',
            'notes': self.get_value(row, ['备注', '说明']) or '',
            'is_active': True
        }

    def get_value(self, row, possible_keys):
        for key in possible_keys:
            if key in row and not pd.isna(row[key]):
                return row[key]
        return None