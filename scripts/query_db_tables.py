"""Query database tables and row counts"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()

from django.db import connection

cursor = connection.cursor()
cursor.execute('SHOW TABLES')
tables = [r[0] for r in cursor.fetchall()]
print('=== Database Tables ===')
for t in tables:
    cursor.execute(f'SELECT COUNT(*) FROM `{t}`')
    cnt = cursor.fetchone()[0]
    print(f'  {t}: {cnt} rows')
