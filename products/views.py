from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import Product
from .serializers import ProductListSerializer, ProductDetailSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().select_related('category')

    # 配置搜索和过滤
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'product_code', 'brand', 'description']
    filterset_fields = {
        'category': ['exact'],
        'brand': ['exact'],
        'is_active': ['exact'],
        'price': ['gte', 'lte'],
        'stock_quantity': ['gte', 'lte'],
    }
    ordering_fields = ['price', 'stock_quantity', 'created_at', 'updated_at', 'name']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return ProductListSerializer
        elif self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductListSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def get_queryset(self):
        queryset = super().get_queryset()

        # 手动处理搜索参数
        search_query = self.request.query_params.get('search', None)
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(product_code__icontains=search_query) |
                Q(brand__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(specification__icontains=search_query)
            )

        # 手动处理分类过滤
        category_id = self.request.query_params.get('category', None)
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # 手动处理品牌过滤
        brand = self.request.query_params.get('brand', None)
        if brand:
            queryset = queryset.filter(brand=brand)

        # 手动处理状态过滤
        is_active = self.request.query_params.get('is_active', None)
        if is_active is not None:
            if is_active.lower() == 'true':
                queryset = queryset.filter(is_active=True)
            elif is_active.lower() == 'false':
                queryset = queryset.filter(is_active=False)

        return queryset

    def list(self, request, *args, **kwargs):
        try:
            page = int(request.query_params.get('page', 1))
            page_size = int(request.query_params.get('page_size', 12))
            search = request.query_params.get('search', '')
            category = request.query_params.get('category', '')
            brand = request.query_params.get('brand', '')
            is_active = request.query_params.get('is_active', '')

            queryset = self.filter_queryset(self.get_queryset())
            total_count = queryset.count()
            total_pages = (total_count + page_size - 1) // page_size

            start_index = (page - 1) * page_size
            end_index = start_index + page_size
            paginated_queryset = queryset[start_index:end_index]

            serializer = self.get_serializer(paginated_queryset, many=True)

            response_data = {
                'products': serializer.data,
                'pagination': {
                    'current_page': page,
                    'page_size': page_size,
                    'total_count': total_count,
                    'total_pages': total_pages,
                    'has_previous': page > 1,
                    'has_next': page < total_pages,
                },
                'filters': {
                    'search': search,
                    'category': category,
                    'brand': brand,
                    'is_active': is_active
                }
            }

            return Response(response_data)

        except Exception as e:
            return Response({
                'error': '获取商品列表失败',
                'detail': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # 保留其他商品相关的方法（brands, search_suggestions, upload_image, update_stock）
    @action(detail=False, methods=['get'])
    def brands(self, request):
        try:
            brands = Product.objects.exclude(brand__isnull=True).exclude(brand='').values_list('brand',
                                                                                               flat=True).distinct()
            return Response({'brands': list(brands)})
        except Exception as e:
            return Response({'error': '获取品牌列表失败', 'detail': str(e)},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def search_suggestions(self, request):
        query = request.query_params.get('q', '')
        if not query:
            return Response({'suggestions': []})

        products = Product.objects.filter(
            Q(name__icontains=query) | Q(product_code__icontains=query)
        )[:10]

        suggestions = [
            {'name': product.name, 'product_code': product.product_code, 'id': product.id}
            for product in products
        ]

        return Response({'suggestions': suggestions})

    @action(detail=True, methods=['post'], parser_classes=[MultiPartParser])
    def upload_image(self, request, pk=None):
        product = self.get_object()
        if 'image' not in request.FILES:
            return Response({'error': '没有图片文件'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            image_file = request.FILES['image']
            product.image = image_file
            product.save()
            return Response({'success': True, 'message': '图片上传成功', 'image_url': product.image.url})
        except Exception as e:
            return Response({'error': '图片上传失败', 'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['patch'])
    def update_stock(self, request, pk=None):
        product = self.get_object()
        quantity = request.data.get('quantity')
        action_type = request.data.get('action', 'set')

        if quantity is None:
            return Response({'error': '需要提供数量'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            quantity = int(quantity)
            if action_type == 'add':
                product.stock_quantity += quantity
            elif action_type == 'subtract':
                product.stock_quantity = max(0, product.stock_quantity - quantity)
            elif action_type == 'set':
                product.stock_quantity = max(0, quantity)
            else:
                return Response({'error': '无效的操作类型'}, status=status.HTTP_400_BAD_REQUEST)

            product.save()
            return Response({'message': '库存更新成功', 'new_stock': product.stock_quantity})

        except ValueError:
            return Response({'error': '数量必须是数字'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': '库存更新失败', 'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)