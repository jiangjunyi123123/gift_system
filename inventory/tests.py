"""
库存模块单元测试
"""
from decimal import Decimal
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from inventory.models import StockMove, StockLock, PurchaseOrder, PurchaseItem
from products.models import Product
from sales.models import Customer, SalesOrder

User = get_user_model()


class StockMoveModelTest(TestCase):
    """库存变动模型测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='warehouse',
            password='test123'
        )
        self.product = Product.objects.create(
            name='库存商品',
            product_code='STK001',
            price=Decimal('50.00'),
            stock_quantity=100
        )

    def test_stock_move_inbound(self):
        """测试入库记录"""
        move = StockMove.objects.create(
            product=self.product,
            move_type='inbound',
            quantity=50,
            before_stock=100,
            after_stock=150,
            created_by=self.user,
            note='采购入库'
        )
        self.assertEqual(move.move_type, 'inbound')
        self.assertEqual(move.quantity, 50)

    def test_stock_move_outbound(self):
        """测试出库记录"""
        move = StockMove.objects.create(
            product=self.product,
            move_type='outbound',
            quantity=30,
            before_stock=100,
            after_stock=70,
            created_by=self.user,
            note='销售出库'
        )
        self.assertEqual(move.move_type, 'outbound')
        self.assertEqual(move.after_stock, 70)


class PurchaseOrderModelTest(TestCase):
    """采购单模型测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='purchaser',
            password='test123'
        )
        self.product = Product.objects.create(
            name='采购商品',
            product_code='PUR001',
            price=Decimal('80.00'),
            stock_quantity=10
        )

    def test_purchase_order_creation(self):
        """测试采购单创建"""
        po = PurchaseOrder.objects.create(
            purchase_number='PO20240001',
            status='pending',
            created_by=self.user
        )
        self.assertEqual(po.status, 'pending')
        self.assertEqual(str(po), '采购单 PO20240001')

    def test_purchase_item_creation(self):
        """测试采购明细创建"""
        po = PurchaseOrder.objects.create(
            purchase_number='PO20240002',
            created_by=self.user
        )
        item = PurchaseItem.objects.create(
            purchase_order=po,
            product=self.product,
            product_name=self.product.name,
            required_qty=50,
            unit_price=Decimal('75.00')
        )
        self.assertEqual(item.required_qty, 50)
        self.assertEqual(item.received_qty, 0)


class StockMoveAPITest(APITestCase):
    """库存变动 API 测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.product = Product.objects.create(
            name='API测试商品',
            product_code='API001',
            price=Decimal('100.00'),
            stock_quantity=100
        )

    def test_create_inbound_move(self):
        """测试创建入库记录"""
        data = {
            'product': self.product.id,
            'move_type': 'inbound',
            'quantity': 50,
            'note': '测试入库'
        }
        response = self.client.post('/api/inventory/stock-moves/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # 验证库存已更新
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 150)

    def test_create_outbound_move(self):
        """测试创建出库记录"""
        data = {
            'product': self.product.id,
            'move_type': 'outbound',
            'quantity': 30,
            'note': '测试出库'
        }
        response = self.client.post('/api/inventory/stock-moves/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # 验证库存已更新
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 70)

    def test_outbound_insufficient_stock(self):
        """测试出库库存不足"""
        data = {
            'product': self.product.id,
            'move_type': 'outbound',
            'quantity': 200,  # 超过库存
            'note': '测试出库'
        }
        response = self.client.post('/api/inventory/stock-moves/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # 验证库存未变
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 100)

    def test_list_stock_moves(self):
        """测试获取库存变动列表"""
        # 先创建一条记录
        StockMove.objects.create(
            product=self.product,
            move_type='inbound',
            quantity=10,
            before_stock=100,
            after_stock=110,
            created_by=self.user
        )
        response = self.client.get('/api/inventory/stock-moves/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_filter_by_move_type(self):
        """测试按类型过滤"""
        StockMove.objects.create(
            product=self.product,
            move_type='inbound',
            quantity=10,
            before_stock=100,
            after_stock=110,
            created_by=self.user
        )
        StockMove.objects.create(
            product=self.product,
            move_type='outbound',
            quantity=5,
            before_stock=110,
            after_stock=105,
            created_by=self.user
        )
        
        response = self.client.get('/api/inventory/stock-moves/', {'move_type': 'inbound'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_search_stock_moves(self):
        """测试搜索库存变动"""
        StockMove.objects.create(
            product=self.product,
            move_type='inbound',
            quantity=10,
            before_stock=100,
            after_stock=110,
            created_by=self.user,
            note='特殊备注'
        )
        response = self.client.get('/api/inventory/stock-moves/', {'search': '特殊备注'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class PurchaseOrderAPITest(APITestCase):
    """采购单 API 测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.product = Product.objects.create(
            name='采购测试商品',
            product_code='PO001',
            price=Decimal('100.00'),
            stock_quantity=10
        )
        
        self.po = PurchaseOrder.objects.create(
            purchase_number='PO-TEST-001',
            status='pending',
            created_by=self.user
        )
        PurchaseItem.objects.create(
            purchase_order=self.po,
            product=self.product,
            product_name=self.product.name,
            required_qty=50
        )

    def test_list_purchase_orders(self):
        """测试获取采购单列表"""
        response = self.client.get('/api/inventory/purchase-orders/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_filter_by_status(self):
        """测试按状态过滤采购单"""
        response = self.client.get('/api/inventory/purchase-orders/', {'status': 'pending'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_purchase_order_detail(self):
        """测试获取采购单详情"""
        response = self.client.get(f'/api/inventory/purchase-orders/{self.po.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['purchase_number'], 'PO-TEST-001')

    def test_update_purchase_status(self):
        """测试更新采购单状态"""
        response = self.client.patch(
            f'/api/inventory/purchase-orders/{self.po.id}/update-status/',
            {'status': 'ordered'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.po.refresh_from_db()
        self.assertEqual(self.po.status, 'ordered')

    def test_delete_purchase_order(self):
        """测试删除采购单"""
        po_id = self.po.id
        response = self.client.delete(f'/api/inventory/purchase-orders/{po_id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(PurchaseOrder.objects.filter(id=po_id).exists())
