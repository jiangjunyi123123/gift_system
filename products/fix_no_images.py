# products/management/commands/fix_no_images.py
import os
from django.core.management.base import BaseCommand
from fix_no_image_products import NoImageFixer


class Command(BaseCommand):
    help = '修复无图片的商品'

    def add_arguments(self, parser):
        parser.add_argument(
            '--excel-file',
            type=str,
            required=True,
            help='包含图片URL的Excel文件路径'
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=20,
            help='每批处理的数量'
        )
        parser.add_argument(
            '--test',
            action='store_true',
            help='测试模式（只处理前5个）'
        )

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        batch_size = options['batch_size']
        test_mode = options['test']

        if not os.path.exists(excel_file):
            self.stdout.write(
                self.style.ERROR(f'Excel文件不存在: {excel_file}')
            )
            return

        self.stdout.write(
            self.style.SUCCESS(f'开始处理无图片商品，使用Excel文件: {excel_file}')
        )

        fixer = NoImageFixer(excel_file)

        if test_mode:
            self.stdout.write('🧪 测试模式：处理前5个无图片商品')
            # 先找出无图片商品，只处理前5个
            no_image_products = fixer.find_no_image_products()[:5]
            # 这里需要修改fixer来支持指定商品列表
        else:
            result = fixer.process_no_image_products(batch_size=batch_size)
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'处理完成! 成功: {result["success"]}, 失败: {result["failed"]}, 总计: {result["total"]}'
                )
            )