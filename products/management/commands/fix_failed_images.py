# products/management/commands/fix_failed_images.py
import os
from django.core.management.base import BaseCommand
from products.failed_analysis import FailedAnalysis
from products.fix_failed import FailedFixer


class Command(BaseCommand):
    help = '处理图片迁移失败的商品'

    def add_arguments(self, parser):
        parser.add_argument(
            '--excel-file',
            type=str,
            required=True,
            help='Excel文件路径'
        )
        parser.add_argument(
            '--analyze-only',
            action='store_true',
            help='只分析不修复'
        )
        parser.add_argument(
            '--fix-missing',
            action='store_true',
            help='修复缺失的商品'
        )
        parser.add_argument(
            '--retry-images',
            action='store_true',
            help='重试失败的图片'
        )

    def handle(self, *args, **options):
        excel_file = options['excel_file']
        analyze_only = options['analyze_only']
        fix_missing = options['fix_missing']
        retry_images = options['retry_images']

        if not os.path.exists(excel_file):
            self.stdout.write(
                self.style.ERROR(f'Excel文件不存在: {excel_file}')
            )
            return

        # 分析失败原因
        analyzer = FailedAnalysis(excel_file)
        failed_list = analyzer.analyze_failed_products()

        if analyze_only:
            return

        # 修复处理
        fixer = FailedFixer(excel_file)

        if fix_missing:
            fixed_count = fixer.fix_missing_products()
            self.stdout.write(
                self.style.SUCCESS(f'修复了 {fixed_count} 个缺失商品')
            )

        if retry_images:
            success_count = fixer.retry_failed_images()
            self.stdout.write(
                self.style.SUCCESS(f'重试成功 {success_count} 个图片')
            )

        if not fix_missing and not retry_images:
            # 默认执行所有修复
            fixed_count = fixer.fix_missing_products()
            success_count = fixer.retry_failed_images()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'修复完成! 创建了 {fixed_count} 个商品，重试成功 {success_count} 个图片'
                )
            )