# 用处理后的 CSV 执行产品数据更新（避免命令行中文路径编码问题）
import os
import subprocess
import sys
from pathlib import Path

def main():
    desktop = Path(os.environ.get('USERPROFILE', ''), 'Desktop')
    csv_path = desktop / '产品_202602131556_已处理.csv'
    if not csv_path.exists():
        print(f'未找到: {csv_path}')
        sys.exit(1)
    root = Path(__file__).resolve().parent.parent
    cmd = [
        sys.executable, 'manage.py', 'update_products_and_images',
        str(csv_path), '.', '--update-only'
    ]
    subprocess.run(cmd, cwd=root)

if __name__ == '__main__':
    main()
