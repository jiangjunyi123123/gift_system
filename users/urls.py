from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, UserProfileViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'profiles', UserProfileViewSet, basename='profile')

# 自定义action的路由
user_custom_patterns = [
    # 认证相关
    path('users/register/', UserViewSet.as_view({'post': 'register'}), name='user-register'),
    path('users/login/', UserViewSet.as_view({'post': 'login'}), name='user-login'),

    # 当前用户操作
    path('users/me/', UserViewSet.as_view({'get': 'me'}), name='user-me'),
    path('users/me/update/', UserViewSet.as_view({'put': 'update_me', 'patch': 'update_me'}), name='user-update-me'),
    path('users/me/change-password/', UserViewSet.as_view({'post': 'change_password'}), name='user-change-password'),

    # 用户管理操作
    path('users/stats/', UserViewSet.as_view({'get': 'stats'}), name='user-stats'),
    path('users/<int:pk>/activate/', UserViewSet.as_view({'post': 'activate'}), name='user-activate'),
    path('users/<int:pk>/quick-update/', UserViewSet.as_view({'put': 'quick_update', 'patch': 'quick_update'}), name='user-quick-update'),

    # 个人资料操作
    path('profiles/my-profile/', UserProfileViewSet.as_view({
        'get': 'my_profile',
        'put': 'my_profile',
        'patch': 'my_profile'
    }), name='profile-my-profile'),
]

urlpatterns = [
    # 包含默认的ViewSet路由
    path('', include(router.urls)),

    # 包含自定义action路由
    path('', include(user_custom_patterns)),
]

# 所有可用的API端点：
"""
# 用户认证相关
POST   /api/auth/users/register/          # 用户注册
POST   /api/auth/users/login/             # 用户登录

# 当前用户操作
GET    /api/auth/users/me/                # 获取当前用户信息
PUT    /api/auth/users/me/update/         # 更新当前用户信息
PATCH  /api/auth/users/me/update/         # 部分更新当前用户信息
POST   /api/auth/users/me/change-password/ # 修改密码

# 用户管理（需要权限）
GET    /api/auth/users/                   # 用户列表（带分页、搜索、筛选）
POST   /api/auth/users/                   # 创建用户（需要权限）
GET    /api/auth/users/{id}/              # 获取用户详情
PUT    /api/auth/users/{id}/              # 更新用户（需要权限）
PATCH  /api/auth/users/{id}/              # 部分更新用户（需要权限）
DELETE /api/auth/users/{id}/              # 删除用户（需要权限）
POST   /api/auth/users/{id}/activate/     # 激活/禁用用户（需要权限）
PUT    /api/auth/users/{id}/quick-update/ # 快速更新用户（用于列表页面）
PATCH  /api/auth/users/{id}/quick-update/ # 快速更新用户（用于列表页面）
GET    /api/auth/users/stats/             # 用户统计（需要权限）

# 用户资料管理
GET    /api/auth/profiles/                # 获取用户资料列表（只能看到自己的）
GET    /api/auth/profiles/{id}/           # 获取资料详情（只能看到自己的）
PUT    /api/auth/profiles/{id}/           # 更新资料（只能更新自己的）
PATCH  /api/auth/profiles/{id}/           # 部分更新资料（只能更新自己的）
GET    /api/auth/profiles/my-profile/     # 获取当前用户资料
PUT    /api/auth/profiles/my-profile/     # 更新当前用户资料
PATCH  /api/auth/profiles/my-profile/     # 部分更新当前用户资料
"""