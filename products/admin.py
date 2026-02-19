from django.contrib import admin
from categories.models import Category
from .models import Product, ProductComposition


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """商品分类后台管理"""
    list_display = ['name', 'level', 'parent', 'created_at']
    list_filter = ['level', 'parent']
    search_fields = ['name']
    list_editable = ['level']

    # 根据级别过滤父级分类选项
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "parent":
            kwargs["queryset"] = Category.objects.filter(level=1)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """商品后台管理"""
    list_display = [
        'product_code',
        'name',
        'specification',
        'unit',
        'price',
        'stock_quantity',
        'get_category_full_path',  # 显示完整分类路径
        'is_active',
        'updated_at'
    ]
    list_filter = ['category__parent', 'category', 'is_active', 'brand']  # 按分类层级过滤
    search_fields = ['product_code', 'name', 'specification']
    list_editable = ['price', 'stock_quantity', 'is_active']
    ordering = ['-updated_at']

    def get_category_full_path(self, obj):
        """在列表页显示完整分类路径"""
        return obj.category.get_full_path() if obj.category_id else '—'

    get_category_full_path.short_description = '完整分类'


@admin.register(ProductComposition)
class ProductCompositionAdmin(admin.ModelAdmin):
    list_display = ['box_product', 'component_product', 'quantity']
    list_filter = ['box_product']
    search_fields = ['box_product__name', 'component_product__name']

    # 字段分组显示
    fieldsets = (
        ('基础信息', {
            'fields': ('product_code', 'name', 'category', 'brand')
        }),
        ('规格信息', {
            'fields': ('specification', 'unit', 'price', 'stock_quantity')
        }),
        ('其他信息', {
            'fields': ('description', 'notes', 'image', 'is_active')
        }),
    )