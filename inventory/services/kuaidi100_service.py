# -*- coding: utf-8 -*-
"""
快递100 实时查询 API 对接
文档: https://api.kuaidi100.com/document/5f0ffb5ebc8da837cbd8aefc
"""
import hashlib
import json
import requests
from django.conf import settings

# 我们前端的快递公司 code -> 快递100 的 com（小写）
EXPRESS_CODE_TO_COM = {
    '': None,  # 未选时需调用方处理
    'SF': 'shunfeng',
    'ZTO': 'zhongtong',
    'YTO': 'yuantong',
    'YD': 'yunda',
    'Yunda': 'yunda',
    'EMS': 'ems',
    'STO': 'shentong',
    'JT': 'jtexpress',
    'JD': 'jd',
    'DBL': 'debangwuliu',
}


def get_com(express_code):
    """将前端/采购单的快递公司代码转为快递100的 com。"""
    if not express_code:
        return None
    code = (express_code or '').strip().upper()
    return EXPRESS_CODE_TO_COM.get(code)


def query_tracking(tracking_number, express_code, phone=''):
    """
    调用快递100实时查询接口。
    :param tracking_number: 单号
    :param express_code: 我们系统的快递公司代码，如 SF、ZTO、YTO
    :param phone: 收寄件人电话（顺丰、中通等必填时可传）
    :return: dict 成功时含 data(list), state, com, nu, message；失败时含 result=False, returnCode, message
    """
    key = getattr(settings, 'KUAIDI100_KEY', '')
    customer = getattr(settings, 'KUAIDI100_CUSTOMER', '')
    if not key or not customer:
        return {'result': False, 'returnCode': '403', 'message': '未配置快递100 Key/Customer'}

    num = (tracking_number or '').strip()
    if not num or len(num) < 6:
        return {'result': False, 'returnCode': '400', 'message': '单号无效或过短'}

    com = get_com(express_code)
    if not com:
        return {'result': False, 'returnCode': '400', 'message': '请选择快递公司（自动识别暂不支持）'}

    param = {
        'com': com,
        'num': num,
        'resultv2': '4',
        'order': 'desc',
        'lang': 'zh',
    }
    if phone:
        param['phone'] = str(phone).strip()

    param_str = json.dumps(param, ensure_ascii=False)
    sign_str = param_str + key + customer
    sign = hashlib.md5(sign_str.encode('utf-8')).hexdigest().upper()

    try:
        resp = requests.post(
            'https://poll.kuaidi100.com/poll/query.do',
            data={
                'customer': customer,
                'sign': sign,
                'param': param_str,
            },
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        return {'result': False, 'returnCode': '500', 'message': f'请求失败: {str(e)}'}
    except Exception as e:
        return {'result': False, 'returnCode': '500', 'message': str(e)}

    if data.get('returnCode') != '200' and data.get('status') != '200':
        return {
            'result': False,
            'returnCode': data.get('returnCode', data.get('status', '')),
            'message': data.get('message', '查询失败'),
        }

    return {
        'result': True,
        'message': data.get('message', 'ok'),
        'nu': data.get('nu'),
        'com': data.get('com'),
        'state': data.get('state'),
        'ischeck': data.get('ischeck'),
        'data': data.get('data') or [],
        'routeInfo': data.get('routeInfo'),
    }
