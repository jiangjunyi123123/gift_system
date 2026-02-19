from celery import shared_task
from inventory.models import PurchaseOrder, LogisticsTracking
from inventory.services.logistics_service import LogisticsService, MockLogisticsService
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


@shared_task
def update_logistics_status():
    """
    定时更新物流状态
    """
    logger.info("开始更新物流状态...")
    
    # 获取所有已下单且有物流单号的采购单
    purchase_orders = PurchaseOrder.objects.filter(
        status='ordered',
        tracking_number__isnull=False,
        tracking_number__ne=''
    )
    
    # 根据配置选择使用真实API还是模拟数据
    if getattr(settings, 'USE_MOCK_LOGISTICS', True):
        logistics_service = MockLogisticsService()
    else:
        logistics_service = LogisticsService()
    
    updated_count = 0
    error_count = 0
    
    for po in purchase_orders:
        try:
            # 获取物流追踪信息
            tracking_info = logistics_service.get_tracking_info(
                po.tracking_number,
                po.express_company
            )
            
            if tracking_info.get('success'):
                # 保存或更新物流追踪信息
                logistics_tracking, created = LogisticsTracking.objects.get_or_create(
                    purchase_order=po,
                    tracking_number=po.tracking_number,
                    defaults={
                        'express_company': po.express_company
                    }
                )
                
                # 解析物流追踪数据
                parsed_data = logistics_service.parse_tracking_data(tracking_info)
                logistics_tracking.tracking_data = parsed_data
                logistics_tracking.latest_status = tracking_info.get('data', {}).get('State', '')
                logistics_tracking.is_completed = logistics_service.is_tracking_complete(tracking_info)
                logistics_tracking.save()
                
                # 如果物流已完成，更新采购单状态
                if logistics_tracking.is_completed and po.status == 'ordered':
                    po.status = 'received'
                    po.save()
                
                updated_count += 1
                logger.info(f"更新物流状态成功: {po.tracking_number}")
            else:
                error_count += 1
                logger.error(f"更新物流状态失败: {po.tracking_number}, 错误: {tracking_info.get('error')}")
                
        except Exception as e:
            error_count += 1
            logger.error(f"更新物流状态异常: {po.tracking_number}, 异常: {str(e)}")
    
    logger.info(f"物流状态更新完成，成功: {updated_count}, 失败: {error_count}")
    return {
        'updated_count': updated_count,
        'error_count': error_count
    }


@shared_task
def update_single_logistics_status(purchase_order_id):
    """
    更新单个采购单的物流状态
    """
    try:
        po = PurchaseOrder.objects.get(id=purchase_order_id)
        
        if not po.tracking_number:
            logger.error(f"采购单 {po.purchase_number} 无物流单号")
            return {'success': False, 'error': '无物流单号'}
        
        # 根据配置选择使用真实API还是模拟数据
        if getattr(settings, 'USE_MOCK_LOGISTICS', True):
            logistics_service = MockLogisticsService()
        else:
            logistics_service = LogisticsService()
        
        # 获取物流追踪信息
        tracking_info = logistics_service.get_tracking_info(
            po.tracking_number,
            po.express_company
        )
        
        if tracking_info.get('success'):
            # 保存或更新物流追踪信息
            logistics_tracking, created = LogisticsTracking.objects.get_or_create(
                purchase_order=po,
                tracking_number=po.tracking_number,
                defaults={
                    'express_company': po.express_company
                }
            )
            
            # 解析物流追踪数据
            parsed_data = logistics_service.parse_tracking_data(tracking_info)
            logistics_tracking.tracking_data = parsed_data
            logistics_tracking.latest_status = tracking_info.get('data', {}).get('State', '')
            logistics_tracking.is_completed = logistics_service.is_tracking_complete(tracking_info)
            logistics_tracking.save()
            
            # 如果物流已完成，更新采购单状态
            if logistics_tracking.is_completed and po.status == 'ordered':
                po.status = 'received'
                po.save()
            
            logger.info(f"更新物流状态成功: {po.tracking_number}")
            return {
                'success': True,
                'tracking_number': po.tracking_number,
                'is_completed': logistics_tracking.is_completed
            }
        else:
            logger.error(f"更新物流状态失败: {po.tracking_number}, 错误: {tracking_info.get('error')}")
            return {
                'success': False,
                'error': tracking_info.get('error', '获取物流信息失败')
            }
            
    except PurchaseOrder.DoesNotExist:
        logger.error(f"采购单不存在: {purchase_order_id}")
        return {'success': False, 'error': '采购单不存在'}
    except Exception as e:
        logger.error(f"更新物流状态异常: {purchase_order_id}, 异常: {str(e)}")
        return {'success': False, 'error': str(e)}
