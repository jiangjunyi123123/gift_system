"""
产品模块单元测试
"""
from decimal import Decimal
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from products.models import Product, ProductVariant
from categories.models import Category

User = get_user_model()


class ProductModelTest(TestCase):
    """产品模型测试"""

    def setUp(self):
        self.category = Category.objects.create(name='测试分类')
        self.product = Product.objects.create(
            name='测试商品',
            product_code='TEST001',
            price=Decimal('99.99'),
            stock_quantity=100,
            category=self.category,
            brand='测试品牌',
            specification='标准规格',
            unit='个',
            is_active=True
        )

    def test_product_creation(self):
        """测试产品创建"""
        self.assertEqual(self.product.name, '测试商品')
        self.assertEqual(self.product.product_code, 'TEST001')
        self.assertEqual(self.product.price, Decimal('99.99'))
        self.assertEqual(self.product.stock_quantity, 100)

    def test_product_str(self):
        """测试产品字符串表示"""
        expected = '测试商品 (标准规格) - TEST001'
        self.assertEqual(str(self.product), expected)

    def test_product_without_specification(self):
        """测试无规格产品的字符串表示"""
        product = Product.objects.create(
            name='无规格商品',
            product_code='TEST002',
            price=Decimal('50.00'),
            specification='',
        )
        expected = '无规格商品 - TEST002'
        self.assertEqual(str(product), expected)


class ProductVariantModelTest(TestCase):
    """产品规格变体测试"""

    def setUp(self):
        self.product = Product.objects.create(
            name='礼盒商品',
            product_code='BOX001',
            price=Decimal('199.00'),
        )
        self.variant = ProductVariant.objects.create(
            product=self.product,
            specification='大号',
            price=Decimal('299.00'),
            stock_quantity=50,
            is_default=True
        )

    def test_variant_creation(self):
        """测试变体创建"""
        self.assertEqual(self.variant.specification, '大号')
        self.assertEqual(self.variant.price, Decimal('299.00'))
        self.assertTrue(self.variant.is_default)

    def test_variant_str(self):
        """测试变体字符串表示"""
        expected = '礼盒商品 - 大号 (¥299.00)'
        self.assertEqual(str(self.variant), expected)


class ProductAPITest(APITestCase):
    """产品 API 测试"""

    def setUp(self):
        # 创建测试用户
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        # 创建测试分类
        self.category = Category.objects.create(name='糖果')

        # 创建测试产品
        self.product1 = Product.objects.create(
            name='巧克力礼盒',
            product_code='CHOC001',
            price=Decimal('128.00'),
            stock_quantity=50,
            category=self.category,
            brand='德芙',
            is_active=True
        )
        self.product2 = Product.objects.create(
            name='糖果组合',
            product_code='CANDY001',
            price=Decimal('68.00'),
            stock_quantity=100,
            category=self.category,
            brand='徐福记',
            is_active=True
        )
        self.product3 = Product.objects.create(
            name='下架商品',
            product_code='OFF001',
            price=Decimal('50.00'),
            stock_quantity=0,
            is_active=False
        )

    def test_list_products(self):
        """测试获取产品列表"""
        response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('products', response.data)
        self.assertIn('pagination', response.data)

    def test_list_products_pagination(self):
        """测试产品列表分页"""
        response = self.client.get('/api/products/', {'page': 1, 'page_size': 2})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['pagination']['page_size'], 2)

    def test_search_products(self):
        """测试产品搜索"""
        response = self.client.get('/api/products/', {'search': '巧克力'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        products = response.data['products']
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]['name'], '巧克力礼盒')

    def test_search_by_product_code(self):
        """测试按货号搜索"""
        response = self.client.get('/api/products/', {'search': 'CANDY001'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        products = response.data['products']
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]['product_code'], 'CANDY001')

    def test_filter_by_brand(self):
        """测试按品牌过滤"""
        response = self.client.get('/api/products/', {'brand': '德芙'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        products = response.data['products']
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]['brand'], '德芙')

    def test_filter_by_active_status(self):
        """测试按上架状态过滤"""
        response = self.client.get('/api/products/', {'is_active': 'true'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        products = response.data['products']
        # 只返回上架商品
        for product in products:
            self.assertTrue(product['is_active'])

    def test_get_product_detail(self):
        """测试获取产品详情"""
        response = self.client.get(f'/api/products/{self.product1.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], '巧克力礼盒')

    def test_get_brands(self):
        """测试获取品牌列表"""
        response = self.client.get('/api/products/brands/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('brands', response.data)
        self.assertIn('德芙', response.data['brands'])
        self.assertIn('徐福记', response.data['brands'])

    def test_search_suggestions(self):
        """测试搜索建议"""
        response = self.client.get('/api/products/search_suggestions/', {'q': '巧克力'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('suggestions', response.data)
        self.assertEqual(len(response.data['suggestions']), 1)

    def test_search_suggestions_empty(self):
        """测试空搜索建议"""
        response = self.client.get('/api/products/search_suggestions/', {'q': ''})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['suggestions'], [])

    def test_update_stock_add(self):
        """测试增加库存"""
        response = self.client.patch(
            f'/api/products/{self.product1.id}/update_stock/',
            {'quantity': 10, 'action': 'add'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['new_stock'], 60)

    def test_update_stock_subtract(self):
        """测试减少库存"""
        response = self.client.patch(
            f'/api/products/{self.product1.id}/update_stock/',
            {'quantity': 20, 'action': 'subtract'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['new_stock'], 30)

    def test_update_stock_set(self):
        """测试设置库存"""
        response = self.client.patch(
            f'/api/products/{self.product1.id}/update_stock/',
            {'quantity': 200, 'action': 'set'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['new_stock'], 200)

    def test_update_stock_no_negative(self):
        """测试库存不会变成负数"""
        response = self.client.patch(
            f'/api/products/{self.product1.id}/update_stock/',
            {'quantity': 1000, 'action': 'subtract'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['new_stock'], 0)

    def test_update_stock_missing_quantity(self):
        """测试缺少数量参数"""
        response = self.client.patch(
            f'/api/products/{self.product1.id}/update_stock/',
            {'action': 'add'}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_stock_invalid_action(self):
        """测试无效的操作类型"""
        response = self.client.patch(
            f'/api/products/{self.product1.id}/update_stock/',
            {'quantity': 10, 'action': 'invalid'}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_product(self):
        """测试创建产品"""
        data = {
            'name': '新商品',
            'product_code': 'NEW001',
            'price': '88.00',
            'stock_quantity': 30,
            'is_active': True,
            'specification': '标准',
            'unit': '个',
            'category': self.category.id  # 非样品商品需要分类
        }
        response = self.client.post('/api/products/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.filter(product_code='NEW001').count(), 1)

    def test_update_product(self):
        """测试更新产品"""
        response = self.client.patch(
            f'/api/products/{self.product1.id}/',
            {'price': '158.00'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product1.refresh_from_db()
        self.assertEqual(self.product1.price, Decimal('158.00'))

    def test_delete_product(self):
        """测试删除产品"""
        product_id = self.product3.id
        response = self.client.delete(f'/api/products/{product_id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.filter(id=product_id).exists())
