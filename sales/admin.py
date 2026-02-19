from django.contrib import admin
from .models import Customer, SalesOrder, OrderItem, SalesSession, ProductRecommendation

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['nickname', 'phone', 'customer_type', 'shipping_method', 'created_at']
    list_filter = ['customer_type', 'shipping_method', 'created_at']
    search_fields = ['nickname', 'phone', 'address']

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1
    readonly_fields = ['subtotal']

@admin.register(SalesOrder)
class SalesOrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'customer', 'total_amount', 'status', 'created_by', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['order_number', 'customer__nickname', 'customer__phone']
    inlines = [OrderItemInline]
    readonly_fields = ['order_number', 'created_at', 'updated_at']

@admin.register(SalesSession)
class SalesSessionAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'created_by', 'total_amount', 'created_at']
    list_filter = ['created_at']
    search_fields = ['session_id', 'created_by__username']

@admin.register(ProductRecommendation)
class ProductRecommendationAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    filter_horizontal = ['recommended_products']