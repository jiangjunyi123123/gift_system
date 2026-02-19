"""
销售模块单元测试
"""
from decimal import Decimal
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from sales.models import Customer, SalesOrder, OrderItem
from products.models import Product

User = get_user_model()


class CustomerModelTest(TestCase):
    """客户模型测试"""

    def setUp(self):
        self.customer = Customer.objects.create(
            nickname='张三',
            phone='13800138000',
            address='北京市朝阳区'
        )

    def test_customer_creation(self):
        """测试客户创建"""
        self.assertEqual(self.customer.nickname, '张三')
        self.assertEqual(self.customer.phone, '13800138000')

    def test_customer_str(self):
        """测试客户字符串表示"""
        self.assertIn('张三', str(self.customer))


class SalesOrderModelTest(TestCase):
    """销售订单模型测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='salesman',
            password='test123'
        )
        self.customer = Customer.objects.create(
            nickname='李四',
            phone='13900139000'
        )
        self.product = Product.objects.create(
            name='测试商品',
            product_code='TEST001',
            price=Decimal('100.00'),
            stock_quantity=50
        )
        self.order = SalesOrder.objects.create(
            customer=self.customer,
            created_by=self.user,
            total_amount=Decimal('200.00'),
            status='pending'
        )

    def test_order_creation(self):
        """测试订单创建"""
        self.assertIsNotNone(self.order.order_number)
        self.assertEqual(self.order.status, 'pending')
        self.assertEqual(self.order.total_amount, Decimal('200.00'))

    def test_order_number_auto_generated(self):
        """测试订单号自动生成"""
        # 订单号应该不为空
        self.assertTrue(len(self.order.order_number) > 0)


class OrderItemModelTest(TestCase):
    """订单明细模型测试"""

    def setUp(self):
        self.user = User.objects.create_user(username='test', password='test123')
        self.customer = Customer.objects.create(nickname='客户A', phone='13800000001')
        self.product = Product.objects.create(
            name='商品A',
            product_code='A001',
            price=Decimal('50.00')
        )
        self.order = SalesOrder.objects.create(
            customer=self.customer,
            created_by=self.user
        )
        self.item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=3,
            unit_price=Decimal('50.00'),
            subtotal=Decimal('150.00')
        )

    def test_order_item_creation(self):
        """测试订单明细创建"""
        self.assertEqual(self.item.quantity, 3)
        self.assertEqual(self.item.subtotal, Decimal('150.00'))


class CustomerAPITest(APITestCase):
    """客户 API 测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.customer = Customer.objects.create(
            nickname='测试客户',
            phone='13800000001',
            address='测试地址'
        )

    def test_list_customers(self):
        """测试获取客户列表"""
        response = self.client.get('/api/sales/customers/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_customer(self):
        """测试创建客户"""
        data = {
            'nickname': '新客户',
            'phone': '13800000002',
            'address': '新地址'
        }
        response = self.client.post('/api/sales/customers/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Customer.objects.filter(nickname='新客户').count(), 1)

    def test_get_customer_detail(self):
        """测试获取客户详情"""
        response = self.client.get(f'/api/sales/customers/{self.customer.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['nickname'], '测试客户')

    def test_update_customer(self):
        """测试更新客户"""
        response = self.client.patch(
            f'/api/sales/customers/{self.customer.id}/',
            {'nickname': '更新后的客户'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.customer.refresh_from_db()
        self.assertEqual(self.customer.nickname, '更新后的客户')

    def test_delete_customer(self):
        """测试删除客户"""
        customer_id = self.customer.id
        response = self.client.delete(f'/api/sales/customers/{customer_id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Customer.objects.filter(id=customer_id).exists())

    def test_customer_order_history(self):
        """测试获取客户订单历史"""
        # 创建一个订单
        SalesOrder.objects.create(
            customer=self.customer,
            created_by=self.user,
            total_amount=Decimal('100.00')
        )
        response = self.client.get(f'/api/sales/customers/{self.customer.id}/order_history/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


class SalesOrderAPITest(APITestCase):
    """销售订单 API 测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.customer = Customer.objects.create(
            nickname='订单客户',
            phone='13800000003'
        )
        self.product = Product.objects.create(
            name='订单商品',
            product_code='ORD001',
            price=Decimal('100.00'),
            stock_quantity=100
        )
        self.order = SalesOrder.objects.create(
            customer=self.customer,
            created_by=self.user,
            total_amount=Decimal('300.00'),
            status='pending'
        )
        OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=3,
            unit_price=Decimal('100.00'),
            subtotal=Decimal('300.00')
        )

    def test_list_orders(self):
        """测试获取订单列表"""
        response = self.client.get('/api/sales/orders/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_search_orders_by_order_number(self):
        """测试按订单号搜索"""
        response = self.client.get('/api/sales/orders/', {'search': self.order.order_number})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_search_orders_by_customer(self):
        """测试按客户搜索"""
        response = self.client.get('/api/sales/orders/', {'search': '订单客户'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_order_detail(self):
        """测试获取订单详情"""
        response = self.client.get(f'/api/sales/orders/{self.order.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['customer'], self.customer.id)

    def test_filter_orders_by_status(self):
        """测试按状态过滤订单"""
        response = self.client.get('/api/sales/orders/', {'status': 'pending'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_order_status(self):
        """测试更新订单状态"""
        response = self.client.patch(
            f'/api/sales/orders/{self.order.id}/',
            {'status': 'confirmed'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, 'confirmed')
