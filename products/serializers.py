from rest_framework import serializers
from categories.models import Category
from .models import Product, ProductVariant


class CategorySerializer(serializers.ModelSerializer):
    full_path = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'level', 'parent', 'full_path']

    def get_full_path(self, obj):
        return obj.get_full_path()


class ProductVariantSerializer(serializers.ModelSerializer):
    """商品规格序列化器"""
    class Meta:
        model = ProductVariant
        fields = ['id', 'specification', 'price', 'stock_quantity', 'is_default', 'is_active']


class ProductListSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), allow_null=True, required=False
    )
    category_name = serializers.SerializerMethodField()
    category_full_path = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()
    variants = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'product_code', 'name', 'specification', 'unit', 'brand',
            'price', 'stock_quantity', 'storage_location', 'category', 'category_name', 'category_full_path',
            'image', 'image_url', 'is_active', 'is_sample', 'variants', 'created_at', 'updated_at'
        ]

    def validate(self, attrs):
        is_sample = attrs.get('is_sample')
        if is_sample is None and self.instance:
            is_sample = self.instance.is_sample
        category = attrs.get('category')
        if self.instance and category is None:
            category = self.instance.category_id and self.instance.category
        if not is_sample and not category:
            raise serializers.ValidationError({'category': '非样品商品必须选择分类。'})
        return attrs

    def get_category_name(self, obj):
        return obj.category.name if obj.category_id else ''

    def get_category_full_path(self, obj):
        return obj.category.get_full_path() if obj.category_id else ''

    def get_image_url(self, obj):
        """获取完整的图片URL"""
        if obj.image:
            # 确保返回完整的URL
            request = self.context.get('request')
            if request and hasattr(obj.image, 'url'):
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None
    
    def get_variants(self, obj):
        """获取启用的规格变体"""
        # 只返回启用的规格
        active_variants = obj.variants.filter(is_active=True)
        return ProductVariantSerializer(active_variants, many=True).data


class ProductDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    image_url = serializers.SerializerMethodField()
    category_full_path = serializers.SerializerMethodField()
    variants = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = '__all__'

    def get_category_full_path(self, obj):
        return obj.category.get_full_path() if obj.category_id else ''

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            if request and hasattr(obj.image, 'url'):
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None
    
    def get_variants(self, obj):
        """获取启用的规格变体"""
        # 只返回启用的规格
        active_variants = obj.variants.filter(is_active=True)
        return ProductVariantSerializer(active_variants, many=True).data