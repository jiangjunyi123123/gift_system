from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet

router = DefaultRouter()
router.register(r'categories', CategoryViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

# 可用的API端点：
# GET    /api/categories/                  # 分类列表（树形结构）
# POST   /api/categories/                  # 创建分类
# GET    /api/categories/{id}/             # 分类详情
# PUT    /api/categories/{id}/             # 更新分类
# PATCH  /api/categories/{id}/             # 部分更新分类
# DELETE /api/categories/{id}/             # 删除分类
# GET    /api/categories/tree/             # 获取分类树
# GET    /api/categories/{id}/products/    # 获取分类下的商品