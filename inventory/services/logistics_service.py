import requests
import json
import time
from django.conf import settings

class LogisticsService:
    """物流追踪服务类"""
    
    def __init__(self):
        # 这里使用快递鸟API作为示例，实际使用时需要注册并获取API Key
        self.api_url = "https://api.kdniao.com/Ebusiness/EbusinessOrderHandle.aspx"
        self.app_id = getattr(settings, 'KDNIAO_APP_ID', '')
        self.app_key = getattr(settings, 'KDNIAO_APP_KEY', '')
    
    def get_tracking_info(self, tracking_number, express_company):
        """
        获取物流追踪信息
        :param tracking_number: 物流单号
        :param express_company: 快递公司代码
        :return: 物流追踪信息
        """
        try:
            # 构建请求参数
            request_data = {
                "ShipperCode": express_company,
                "LogisticCode": tracking_number
            }
            
            # 构建完整请求
            data = {
                "RequestData": json.dumps(request_data),
                "EBusinessID": self.app_id,
                "RequestType": "1002",
                "DataSign": self._generate_sign(json.dumps(request_data)),
                "DataType": "2"
            }
            
            # 发送请求
            response = requests.post(self.api_url, data=data, timeout=10)
            
            # 解析响应
            result = response.json()
            
            if result.get('Success'):
                return {
                    'success': True,
                    'data': result,
                    'tracking_number': tracking_number,
                    'express_company': express_company
                }
            else:
                return {
                    'success': False,
                    'error': result.get('Reason', '获取物流信息失败'),
                    'tracking_number': tracking_number,
                    'express_company': express_company
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'tracking_number': tracking_number,
                'express_company': express_company
            }
    
    def _generate_sign(self, data):
        """
        生成签名
        :param data: 请求数据
        :return: 签名
        """
        import hashlib
        import base64
        
        sign_str = data + self.app_key
        sign = hashlib.md5(sign_str.encode('utf-8')).hexdigest()
        return base64.b64encode(sign.encode('utf-8')).decode('utf-8')
    
    def parse_tracking_data(self, tracking_info):
        """
        解析物流追踪数据
        :param tracking_info: 物流追踪信息
        :return: 解析后的物流追踪数据
        """
        if not tracking_info.get('success'):
            return []
        
        traces = tracking_info.get('data', {}).get('Traces', [])
        parsed_traces = []
        
        for trace in traces:
            parsed_traces.append({
                'time': trace.get('AcceptTime', ''),
                'location': trace.get('AcceptStation', ''),
                'status': self._parse_status(tracking_info.get('data', {}).get('State', ''))
            })
        
        return parsed_traces
    
    def _parse_status(self, state):
        """
        解析物流状态
        :param state: 物流状态代码
        :return: 物流状态描述
        """
        status_map = {
            '0': '暂无记录',
            '1': '已揽收',
            '2': '在途中',
            '3': '已签收',
            '4': '派送中',
            '5': '退回中',
            '6': '已退回'
        }
        return status_map.get(state, '未知状态')
    
    def is_tracking_complete(self, tracking_info):
        """
        判断物流是否已完成
        :param tracking_info: 物流追踪信息
        :return: 是否已完成
        """
        if not tracking_info.get('success'):
            return False
        
        state = tracking_info.get('data', {}).get('State', '')
        return state in ['3', '6']  # 已签收或已退回


# 当快递鸟API不可用时，使用模拟数据
class MockLogisticsService:
    """模拟物流追踪服务类"""
    
    def get_tracking_info(self, tracking_number, express_company):
        """
        获取模拟物流追踪信息
        :param tracking_number: 物流单号
        :param express_company: 快递公司代码
        :return: 模拟物流追踪信息
        """
        # 模拟物流追踪信息
        mock_data = {
            "Success": True,
            "State": "3",
            "ShipperCode": express_company,
            "LogisticCode": tracking_number,
            "Traces": [
                {
                    "AcceptTime": "2024-01-20 18:30:00",
                    "AcceptStation": "【深圳市南山区】快递已签收，签收人：王女士"
                },
                {
                    "AcceptTime": "2024-01-20 14:20:00",
                    "AcceptStation": "【深圳市南山区】快递正在派送中，派送员：李师傅，电话：138****1234"
                },
                {
                    "AcceptTime": "2024-01-20 10:15:00",
                    "AcceptStation": "【深圳市南山区】快递已到达网点"
                },
                {
                    "AcceptTime": "2024-01-19 18:00:00",
                    "AcceptStation": "【广州市白云区】快递已发出"
                },
                {
                    "AcceptTime": "2024-01-19 12:00:00",
                    "AcceptStation": "【广州市白云区】快递已揽收"
                }
            ]
        }
        
        return {
            'success': True,
            'data': mock_data,
            'tracking_number': tracking_number,
            'express_company': express_company
        }
    
    def parse_tracking_data(self, tracking_info):
        """
        解析物流追踪数据
        :param tracking_info: 物流追踪信息
        :return: 解析后的物流追踪数据
        """
        if not tracking_info.get('success'):
            return []
        
        traces = tracking_info.get('data', {}).get('Traces', [])
        parsed_traces = []
        
        for trace in traces:
            parsed_traces.append({
                'time': trace.get('AcceptTime', ''),
                'location': trace.get('AcceptStation', ''),
                'status': self._parse_status(tracking_info.get('data', {}).get('State', ''))
            })
        
        return parsed_traces
    
    def _parse_status(self, state):
        """
        解析物流状态
        :param state: 物流状态代码
        :return: 物流状态描述
        """
        status_map = {
            '0': '暂无记录',
            '1': '已揽收',
            '2': '在途中',
            '3': '已签收',
            '4': '派送中',
            '5': '退回中',
            '6': '已退回'
        }
        return status_map.get(state, '未知状态')
    
    def is_tracking_complete(self, tracking_info):
        """
        判断物流是否已完成
        :param tracking_info: 物流追踪信息
        :return: 是否已完成
        """
        if not tracking_info.get('success'):
            return False
        
        state = tracking_info.get('data', {}).get('State', '')
        return state in ['3', '6']  # 已签收或已退回
