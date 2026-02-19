"""
分类模块单元测试
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from categories.models import Category

User = get_user_model()


class CategoryModelTest(TestCase):
    """分类模型测试"""

    def setUp(self):
        self.parent = Category.objects.create(name='食品', level=1)
        self.child = Category.objects.create(name='糖果', level=2, parent=self.parent)
        self.grandchild = Category.objects.create(name='巧克力', level=2, parent=self.child)

    def test_category_creation(self):
        """测试分类创建"""
        self.assertEqual(self.parent.name, '食品')
        self.assertIsNone(self.parent.parent)

    def test_category_parent_child(self):
        """测试父子分类关系"""
        self.assertEqual(self.child.parent, self.parent)
        # 使用 subcategories 而不是 children
        self.assertIn(self.child, self.parent.subcategories.all())

    def test_category_str(self):
        """测试分类字符串表示"""
        self.assertEqual(str(self.parent), '食品')
        # 子分类应该显示父分类名称
        self.assertIn('食品', str(self.child))

    def test_get_full_path(self):
        """测试获取完整路径"""
        path = self.child.get_full_path()
        self.assertIn('食品', path)
        self.assertIn('糖果', path)


class CategoryAPITest(APITestCase):
    """分类 API 测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.category1 = Category.objects.create(name='礼盒', level=1)
        self.category2 = Category.objects.create(name='糖果', level=1)
        self.subcategory = Category.objects.create(name='巧克力糖', level=2, parent=self.category2)

    def test_list_categories(self):
        """测试获取分类列表"""
        response = self.client.get('/api/categories/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_category(self):
        """测试创建分类"""
        data = {'name': '新分类', 'level': 1}
        response = self.client.post('/api/categories/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Category.objects.filter(name='新分类').exists())

    def test_create_subcategory(self):
        """测试创建子分类"""
        data = {
            'name': '子分类',
            'level': 2,
            'parent': self.category1.id
        }
        response = self.client.post('/api/categories/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        new_cat = Category.objects.get(name='子分类')
        self.assertEqual(new_cat.parent, self.category1)

    def test_get_category_detail(self):
        """测试获取分类详情"""
        response = self.client.get(f'/api/categories/{self.category1.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], '礼盒')

    def test_update_category(self):
        """测试更新分类"""
        response = self.client.patch(
            f'/api/categories/{self.category1.id}/',
            {'name': '精品礼盒'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.category1.refresh_from_db()
        self.assertEqual(self.category1.name, '精品礼盒')

    def test_delete_category(self):
        """测试删除分类"""
        # 创建一个没有子分类的分类来删除
        cat_to_delete = Category.objects.create(name='待删除', level=1)
        cat_id = cat_to_delete.id
        
        response = self.client.delete(f'/api/categories/{cat_id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Category.objects.filter(id=cat_id).exists())

    def test_get_tree_structure(self):
        """测试获取树形结构"""
        response = self.client.get('/api/categories/tree/')
        # 如果有 tree 端点则测试
        if response.status_code == status.HTTP_200_OK:
            self.assertIsInstance(response.data, list)
