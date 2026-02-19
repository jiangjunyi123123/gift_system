# ultimate_fix_sales.py
import os
import sys
import django
from django.core.management import execute_from_command_line
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gift_system.settings')
django.setup()


def ultimate_fix():
    print("🚀 开始终极修复销售模块...")

    # 步骤1: 禁用外键约束并删除所有表
    print("步骤1: 删除所有销售相关表...")
    with connection.cursor() as cursor:
        # 禁用外键检查
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")

        # 获取所有销售相关的表
        cursor.execute("SHOW TABLES LIKE 'sales_%'")
        sales_tables = [row[0] for row in cursor.fetchall()]

        print(f"找到 {len(sales_tables)} 个销售相关表:")
        for table in sales_tables:
            print(f"  - {table}")

        # 删除所有表
        for table in sales_tables:
            try:
                cursor.execute(f"DROP TABLE IF EXISTS {table}")
                print(f"✅ 已删除: {table}")
            except Exception as e:
                print(f"❌ 删除失败 {table}: {e}")

        # 重新启用外键检查
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

        # 删除迁移记录
        cursor.execute("DELETE FROM django_migrations WHERE app = 'sales'")
        print("✅ 已删除迁移记录")

    # 步骤2: 创建迁移文件
    print("步骤2: 创建新的迁移文件...")
    try:
        execute_from_command_line(['manage.py', 'makemigrations', 'sales'])
        print("✅ 迁移文件创建成功")
    except Exception as e:
        print(f"❌ 创建迁移文件失败: {e}")
        return False

    # 步骤3: 执行迁移
    print("步骤3: 执行数据库迁移...")
    try:
        execute_from_command_line(['manage.py', 'migrate', 'sales'])
        print("✅ 数据库迁移成功")
    except Exception as e:
        print(f"❌ 数据库迁移失败: {e}")
        return False

    print("🎉 销售模块终极修复完成！")
    return True


if __name__ == '__main__':
    if ultimate_fix():
        print("✅ 所有操作成功完成！")
        print("📊 现在可以开始使用新的销售模块了！")
    else:
        print("❌ 修复失败")
        sys.exit(1)