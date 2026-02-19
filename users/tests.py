"""
用户模块单元测试
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from users.models import UserProfile

User = get_user_model()


class UserModelTest(TestCase):
    """用户模型测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            role='staff'
        )

    def test_user_creation(self):
        """测试用户创建"""
        self.assertEqual(self.user.username, 'testuser')
        self.assertEqual(self.user.role, 'staff')
        self.assertTrue(self.user.is_active)

    def test_user_password_hashed(self):
        """测试密码已加密"""
        self.assertNotEqual(self.user.password, 'testpass123')
        self.assertTrue(self.user.check_password('testpass123'))

    def test_superuser_creation(self):
        """测试超级用户创建"""
        admin = User.objects.create_superuser(
            username='admin',
            password='admin123'
        )
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_staff)


class UserProfileModelTest(TestCase):
    """用户资料模型测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='profileuser',
            password='test123'
        )
        self.profile = UserProfile.objects.create(
            user=self.user,
            department='销售部'
        )

    def test_profile_creation(self):
        """测试用户资料创建"""
        self.assertEqual(self.profile.department, '销售部')

    def test_profile_user_relation(self):
        """测试用户资料关联"""
        self.assertEqual(self.profile.user, self.user)


class UserAuthAPITest(APITestCase):
    """用户认证 API 测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='authuser',
            password='authpass123',
            role='staff'
        )

    def test_login_success(self):
        """测试登录成功"""
        response = self.client.post('/api/auth/users/login/', {
            'username': 'authuser',
            'password': 'authpass123'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertIn('user', response.data)

    def test_login_wrong_password(self):
        """测试密码错误"""
        response = self.client.post('/api/auth/users/login/', {
            'username': 'authuser',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_nonexistent_user(self):
        """测试不存在的用户"""
        response = self.client.post('/api/auth/users/login/', {
            'username': 'nonexistent',
            'password': 'anypassword'
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_register_success(self):
        """测试注册成功"""
        response = self.client.post('/api/auth/users/register/', {
            'username': 'newuser',
            'email': 'newuser@test.com',
            'password': 'NewPass123!',
            'password_confirm': 'NewPass123!',
            'first_name': '新',
            'last_name': '用户'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_password_mismatch(self):
        """测试注册密码不匹配"""
        response = self.client.post('/api/auth/users/register/', {
            'username': 'newuser2',
            'email': 'newuser2@test.com',
            'password': 'Pass123!',
            'password_confirm': 'Pass456!',
            'first_name': '新',
            'last_name': '用户'
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class UserAPITest(APITestCase):
    """用户管理 API 测试"""

    def setUp(self):
        # 创建老板用户（有完整权限）
        self.owner = User.objects.create_user(
            username='owner',
            password='owner123',
            role='owner'
        )
        # 创建普通员工
        self.staff = User.objects.create_user(
            username='staff',
            password='staff123',
            role='staff'
        )
        self.client = APIClient()

    def test_get_current_user(self):
        """测试获取当前用户信息"""
        self.client.force_authenticate(user=self.staff)
        response = self.client.get('/api/auth/users/me/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'staff')

    def test_update_current_user(self):
        """测试更新当前用户信息"""
        self.client.force_authenticate(user=self.staff)
        response = self.client.patch('/api/auth/users/me/update/', {
            'first_name': '张三'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_change_password(self):
        """测试修改密码"""
        self.client.force_authenticate(user=self.staff)
        response = self.client.post('/api/auth/users/me/change-password/', {
            'old_password': 'staff123',
            'new_password': 'newpass456',
            'new_password_confirm': 'newpass456'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证新密码可用
        self.staff.refresh_from_db()
        self.assertTrue(self.staff.check_password('newpass456'))

    def test_change_password_wrong_old(self):
        """测试修改密码时旧密码错误"""
        self.client.force_authenticate(user=self.staff)
        response = self.client.post('/api/auth/users/me/change-password/', {
            'old_password': 'wrongold',
            'new_password': 'newpass456',
            'new_password_confirm': 'newpass456'
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_owner_can_list_users(self):
        """测试老板可以查看用户列表"""
        self.client.force_authenticate(user=self.owner)
        response = self.client.get('/api/auth/users/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('users', response.data)

    def test_staff_cannot_list_users(self):
        """测试员工不能查看用户列表"""
        self.client.force_authenticate(user=self.staff)
        response = self.client.get('/api/auth/users/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_can_create_user(self):
        """测试老板可以创建用户"""
        self.client.force_authenticate(user=self.owner)
        response = self.client.post('/api/auth/users/', {
            'username': 'newstaff',
            'email': 'newstaff@test.com',
            'password': 'NewPass123!',
            'password_confirm': 'NewPass123!',
            'first_name': '新',
            'last_name': '员工',
            'role': 'staff'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_staff_cannot_create_user(self):
        """测试员工不能创建用户"""
        self.client.force_authenticate(user=self.staff)
        response = self.client.post('/api/auth/users/', {
            'username': 'newstaff2',
            'email': 'newstaff2@test.com',
            'password': 'NewPass123!',
            'password_confirm': 'NewPass123!',
            'first_name': '新',
            'last_name': '员工',
            'role': 'staff'
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_can_delete_user(self):
        """测试老板可以删除用户"""
        self.client.force_authenticate(user=self.owner)
        response = self.client.delete(f'/api/auth/users/{self.staff.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_cannot_delete_self(self):
        """测试不能删除自己"""
        self.client.force_authenticate(user=self.owner)
        response = self.client.delete(f'/api/auth/users/{self.owner.id}/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_activate_deactivate_user(self):
        """测试激活/禁用用户"""
        self.client.force_authenticate(user=self.owner)
        
        # 禁用用户
        response = self.client.post(f'/api/auth/users/{self.staff.id}/activate/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.staff.refresh_from_db()
        self.assertFalse(self.staff.is_active)
        
        # 再次激活
        response = self.client.post(f'/api/auth/users/{self.staff.id}/activate/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.staff.refresh_from_db()
        self.assertTrue(self.staff.is_active)


class UserProfileAPITest(APITestCase):
    """用户资料 API 测试"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='profiletest',
            password='test123'
        )
        # 创建用户资料
        self.profile, _ = UserProfile.objects.get_or_create(user=self.user)
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_list_my_profiles(self):
        """测试获取我的资料列表"""
        response = self.client.get('/api/auth/profiles/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_profile_detail(self):
        """测试获取资料详情"""
        response = self.client.get(f'/api/auth/profiles/{self.profile.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_profile(self):
        """测试更新资料"""
        response = self.client.patch(f'/api/auth/profiles/{self.profile.id}/', {
            'department': '技术部'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 验证更新成功
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.department, '技术部')
