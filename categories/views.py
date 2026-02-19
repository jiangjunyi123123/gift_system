from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import Category
from .serializers import CategorySerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().prefetch_related('subcategories')
    serializer_class = CategorySerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['level', 'name', 'created_at']
    ordering = ['level', 'name']

    def get_queryset(self):
        """优化查询集"""
        queryset = super().get_queryset()
        return queryset

    def list(self, request, *args, **kwargs):
        """重写list方法，提供树形结构数据"""
        try:
            queryset = self.filter_queryset(self.get_queryset())

            # 获取一级分类
            level1_categories = queryset.filter(level=1).order_by('name')

            categories_data = []
            for category in level1_categories:
                category_data = self.get_serializer(category).data

                # 获取二级分类
                subcategories = category.subcategories.all().order_by('name')
                category_data['subcategories'] = CategorySerializer(
                    subcategories, many=True, context={'request': request}
                ).data

                categories_data.append(category_data)

            return Response(categories_data)

        except Exception as e:
            return Response({
                'error': '获取分类列表失败',
                'detail': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def create(self, request, *args, **kwargs):
        """创建分类，处理父子关系"""
        try:
            data = request.data.copy()

            # 验证数据
            name = data.get('name', '').strip()
            if not name:
                return Response({
                    'error': '分类名称不能为空'
                }, status=status.HTTP_400_BAD_REQUEST)

            level = int(data.get('level', 1))
            parent_id = data.get('parent')

            # 验证级别和父级关系
            if level == 2 and not parent_id:
                return Response({
                    'error': '二级分类必须选择上级分类'
                }, status=status.HTTP_400_BAD_REQUEST)

            if level == 1 and parent_id:
                return Response({
                    'error': '一级分类不能有上级分类'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 检查名称是否重复
            existing_category = Category.objects.filter(
                name=name,
                level=level,
                parent_id=parent_id if level == 2 else None
            ).first()

            if existing_category:
                return Response({
                    'error': '该分类名称已存在'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 创建分类
            category = Category.objects.create(
                name=name,
                level=level,
                parent_id=parent_id if level == 2 else None
            )

            serializer = self.get_serializer(category)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({
                'error': '创建分类失败',
                'detail': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def destroy(self, request, *args, **kwargs):
        """删除分类，检查关联商品"""
        try:
            instance = self.get_object()

            # 检查是否有子分类
            if instance.subcategories.exists():
                return Response({
                    'error': '该分类下有子分类，无法删除'
                }, status=status.HTTP_400_BAD_REQUEST)

            # 检查是否有商品关联
            if instance.product_set.exists():
                return Response({
                    'error': '该分类下有商品，无法删除'
                }, status=status.HTTP_400_BAD_REQUEST)

            instance.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        except Exception as e:
            return Response({
                'error': '删除分类失败',
                'detail': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def tree(self, request):
        """获取完整的分类树形结构"""
        try:
            categories = Category.objects.filter(level=1).prefetch_related('subcategories').order_by('name')
            serializer = self.get_serializer(categories, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({
                'error': '获取分类树失败',
                'detail': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def products(self, request, pk=None):
        """获取分类下的商品列表"""
        try:
            category = self.get_object()
            products = category.product_set.all().select_related('category')

            from products.serializers import ProductListSerializer
            serializer = ProductListSerializer(products, many=True, context={'request': request})
            return Response(serializer.data)

        except Exception as e:
            return Response({
                'error': '获取分类商品失败',
                'detail': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)