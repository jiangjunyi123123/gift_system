from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet

router = DefaultRouter()
router.register(r'products', ProductViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

# 可用的API端点：
# GET    /api/products/                    # 商品列表（支持搜索、过滤、分页）
# POST   /api/products/                    # 创建商品
# GET    /api/products/{id}/               # 商品详情
# PUT    /api/products/{id}/               # 更新商品
# PATCH  /api/products/{id}/               # 部分更新商品
# DELETE /api/products/{id}/               # 删除商品
# GET    /api/products/brands/             # 获取品牌列表
# GET    /api/products/search_suggestions/ # 搜索建议
# POST   /api/products/{id}/upload_image/  # 上传图片
# PATCH  /api/products/{id}/update_stock/  # 更新库存
# 注意：分类相关端点已移到 /api/categories/ 路径