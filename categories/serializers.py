from rest_framework import serializers
from .models import Category

class CategorySerializer(serializers.ModelSerializer):
    full_path = serializers.SerializerMethodField()
    product_count = serializers.SerializerMethodField()
    subcategories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'level', 'parent', 'full_path', 'product_count', 'subcategories', 'created_at']
        read_only_fields = ['full_path', 'product_count', 'subcategories']

    def get_full_path(self, obj):
        return obj.get_full_path()

    def get_product_count(self, obj):
        return obj.product_set.count()

    def get_subcategories(self, obj):
        if obj.level == 1:
            return CategorySerializer(obj.subcategories.all(), many=True).data
        return []