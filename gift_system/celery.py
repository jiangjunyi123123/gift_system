import os
from celery import Celery

# 设置Django环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')

app = Celery('gift_system')

# 使用Django设置文件配置Celery
app.config_from_object('django.conf:settings', namespace='CELERY')

# 自动发现任务
app.autodiscover_tasks()

# 配置定时任务
app.conf.beat_schedule = {
    'update-logistics-status-every-30-minutes': {
        'task': 'inventory.tasks.update_logistics_status',
        'schedule': 1800,  # 30分钟
    },
}

app.conf.timezone = 'Asia/Shanghai'
