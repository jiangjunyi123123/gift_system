# 处理产品 CSV：去除单位含「箱、包、袋」的行，其余单位统一为 pcs
# 用法: python scripts/process_product_csv_units.py [产品CSV路径]
#       不传参数时默认: 用户桌面\产品_202602131556.csv
# 输出: 同目录下 产品_202602131556_已处理.csv

import os
import sys
from pathlib import Path

import pandas as pd

# 要排除的单位（整列为箱/包/袋 的行会删除）
EXCLUDE_UNITS = ('箱', '包', '袋')
OUTPUT_UNIT = 'pcs'

DEFAULT_FILENAME = '产品_202602131556.csv'


def main():
    if len(sys.argv) >= 2:
        src = Path(sys.argv[1]).resolve()
    else:
        desktop = Path(os.environ.get('USERPROFILE', ''), 'Desktop')
        src = desktop / DEFAULT_FILENAME
    if not src.exists():
        print(f'文件不存在: {src}')
        sys.exit(1)

    # 读取
    try:
        df = pd.read_csv(src, encoding='utf-8-sig')
    except Exception:
        try:
            df = pd.read_csv(src, encoding='gbk')
        except Exception as e:
            print(f'读取失败: {e}')
            sys.exit(1)

    # 列名去空格
    df.columns = df.columns.str.strip()
    if '单位' not in df.columns:
        print('未找到「单位」列，当前列名:', list(df.columns))
        sys.exit(1)

    before = len(df)
    # 单位转为字符串并去空格
    unit_col = df['单位'].astype(str).str.strip()
    # 删除单位为 箱/包/袋 的行
    mask_drop = unit_col.isin(EXCLUDE_UNITS)
    df = df[~mask_drop].copy()
    dropped = before - len(df)
    # 其余全部设为 pcs
    df['单位'] = OUTPUT_UNIT
    out_path = src.parent / (src.stem + '_已处理.csv')
    df.to_csv(out_path, index=False, encoding='utf-8-sig')
    print(f'已处理: 删除单位含 箱/包/袋 的行 {dropped} 条，保留 {len(df)} 条，单位已设为 pcs')
    print(f'已保存: {out_path}')
    return str(out_path)


if __name__ == '__main__':
    main()
