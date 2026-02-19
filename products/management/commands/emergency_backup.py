# products/management/commands/emergency_backup.py
from django.core.management.base import BaseCommand
from products.backup_images import emergency_backup


class Command(BaseCommand):
    help = '紧急备份所有商品图片到本地'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.WARNING('🚨 紧急图片备份启动!')
        )
        self.stdout.write(
            self.style.WARNING('⚠️  百草图片可能随时无法访问，建议立即备份!')
        )
        
        emergency_backup()
        
        self.stdout.write(
            self.style.SUCCESS('🎉 紧急备份完成!')
        )