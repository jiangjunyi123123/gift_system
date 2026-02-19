from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('admin/', admin.site.urls),

    # JWT 认证端点
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # API 路由
    path('api/auth/', include('users.urls')),
    path('api/', include('categories.urls')),
    path('api/', include('products.urls')),
    path('api/sales/', include('sales.urls')),  # 销售API
    path('api/inventory/', include('inventory.urls')),  # 库存API
    path('api/', include('suppliers.urls')),  # 供应商与物流API
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)