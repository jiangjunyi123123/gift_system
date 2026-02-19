# 临时脚本：用 Python 解析桌面路径并执行更新，避免 PowerShell 编码问题
import os
import sys
import subprocess

def main():
    desk = os.path.join(os.environ.get('USERPROFILE', ''), 'Desktop')
    if not os.path.isdir(desk):
        print('Desktop not found:', desk)
        return 1

    # 找产品数据文件（产品_202602131556.csv 或同目录下第一个含 202602131556 的 csv/xlsx）
    product_file = None
    image_folder = None
    for f in os.listdir(desk):
        if '202602131556' not in f:
            continue
        path = os.path.join(desk, f)
        if os.path.isfile(path):
            if f.endswith('.csv') and '图片' not in f and 'ͼƬ' not in f:
                product_file = path
                break
            if f.endswith('.csv') and product_file is None:
                product_file = path
        elif os.path.isdir(path) and '图片' in f or 'ͼƬ' in f:
            image_folder = path

    if not product_file:
        for f in os.listdir(desk):
            if f.endswith('.csv') and '202602' in f:
                product_file = os.path.join(desk, f)
                break
    if not product_file:
        print('No product CSV found on Desktop')
        return 1

    # 图片目录：同名_图片 的文件夹，或名为“图片”的文件夹，否则用桌面
    for f in os.listdir(desk):
        path = os.path.join(desk, f)
        if os.path.isdir(path) and '202602131556' in f:
            image_folder = path
            break
    if not image_folder:
        image_folder = desk

    print('Product file:', product_file)
    print('Image folder:', image_folder)
    print()

    # 先 dry-run
    ret = subprocess.run([
        sys.executable, 'manage.py', 'update_products_and_images',
        product_file, image_folder, '--dry-run'
    ], cwd=os.path.dirname(os.path.abspath(__file__)))
    if ret.returncode != 0:
        return ret.returncode

    print('\n--- 正式执行 ---\n')
    ret = subprocess.run([
        sys.executable, 'manage.py', 'update_products_and_images',
        product_file, image_folder
    ], cwd=os.path.dirname(os.path.abspath(__file__)))
    return ret.returncode

if __name__ == '__main__':
    sys.exit(main() or 0)
