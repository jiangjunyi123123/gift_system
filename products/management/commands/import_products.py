import os
import pandas as pd
from django.core.management.base import BaseCommand
from products.models import Category, Product

class Command(BaseCommand):
    help = '从Excel文件导入商品数据到现有分类系统'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='Excel文件路径')
        parser.add_argument('--dry-run', action='store_true', help='模拟运行，不实际保存数据')

    def handle(self, *args, **options):
        file_path = options['file_path']
        dry_run = options['dry_run']
        
        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'文件不存在: {file_path}'))
            return

        try:
            # 读取Excel文件
            df = pd.read_excel(file_path)
            self.stdout.write(f'成功读取Excel文件，共 {len(df)} 行数据')
            
            # 显示列名用于调试
            self.stdout.write(f"Excel列名: {list(df.columns)}")
            
            # 显示前几行数据
            self.stdout.write("前3行数据样例:")
            for i in range(min(3, len(df))):
                self.stdout.write(f"行 {i+1}: {dict(df.iloc[i])}")
            
            # 显示现有分类
            existing_categories = list(Category.objects.all())
            self.stdout.write(f"\n现有分类: {[cat.name for cat in existing_categories]}")
            
            if dry_run:
                self.stdout.write(self.style.WARNING("=== 模拟运行模式 ==="))
            
            imported_count = 0
            skipped_count = 0
            category_created_count = 0
            errors = []
            
            for index, row in df.iterrows():
                try:
                    # 跳过空行
                    if pd.isna(row.get('货号')) or str(row.get('货号')).strip() == '':
                        skipped_count += 1
                        continue
                    
                    # 处理分类 - 使用'类别'列
                    category_name = str(row.get('类别', '')).strip()
                    if not category_name:
                        category_name = '未分类'
                    
                    # 获取或创建分类
                    category, created = Category.objects.get_or_create(name=category_name)
                    if created:
                        category_created_count += 1
                        self.stdout.write(f'创建新分类: {category_name}')
                    
                    # 处理货号
                    product_code = str(row.get('货号', '')).strip()
                    
                    # 检查是否已存在
                    if Product.objects.filter(product_code=product_code).exists():
                        self.stdout.write(f'第 {index+2} 行跳过: 货号 {product_code} 已存在')
                        skipped_count += 1
                        continue
                    
                    # 处理价格和库存（处理可能的空值）
                    try:
                        price = float(row.get('标准售价', 0) or 0)
                    except (ValueError, TypeError):
                        price = 0.0
                    
                    try:
                        stock = int(row.get('库存数', 0) or 0)
                    except (ValueError, TypeError):
                        stock = 0
                    
                    # 创建商品对象
                    product = Product(
                        product_code=product_code,
                        name=str(row.get('产品名称', '')).strip() or f'产品_{product_code}',
                        specification=str(row.get('规格', '')).strip(),
                        unit=str(row.get('单位', '')).strip(),
                        price=price,
                        stock_quantity=stock,
                        category=category,
                        brand=str(row.get('品牌', '')).strip(),
                        description=str(row.get('描述', '')).strip(),
                        notes=str(row.get('备注', '')).strip(),
                    )
                    
                    if not dry_run:
                        product.save()
                        imported_count += 1
                    else:
                        # 模拟模式只计数
                        imported_count += 1
                    
                    if imported_count % 50 == 0:
                        status = '[模拟] ' if dry_run else ''
                        self.stdout.write(f'{status}已处理 {imported_count} 条记录...')
                        
                except Exception as e:
                    error_msg = f'第 {index+2} 行导入失败: {str(e)}'
                    self.stdout.write(self.style.ERROR(error_msg))
                    errors.append(error_msg)
                    skipped_count += 1
                    continue
            
            # 输出最终结果
            result_style = self.style.WARNING if dry_run else self.style.SUCCESS
            self.stdout.write(
                result_style(
                    f'\n=== {"模拟运行" if dry_run else "导入完成"} ===\n'
                    f'成功{"模拟导入" if dry_run else "导入"}: {imported_count} 条\n'
                    f'创建新分类: {category_created_count} 个\n'
                    f'跳过: {skipped_count} 条\n'
                    f'总计处理: {len(df)} 条\n'
                    f'错误数: {len(errors)} 条'
                )
            )
            
            if errors:
                self.stdout.write(self.style.WARNING('\n错误详情:'))
                for error in errors[:10]:
                    self.stdout.write(f"  - {error}")
                if len(errors) > 10:
                    self.stdout.write(f"  - ... 还有 {len(errors)-10} 个错误")
                    
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'导入过程出错: {str(e)}'))