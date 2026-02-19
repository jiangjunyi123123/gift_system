# sales/views.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from django.db.models import Sum, Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.core.files.storage import default_storage
from django.conf import settings
from datetime import datetime, timedelta
import json
import os

from .models import Customer, SalesOrder, OrderItem, SalesSession, ProductRecommendation, CustomerVisit
from .serializers import (
    CustomerSerializer, SalesOrderSerializer, OrderItemSerializer,
    SalesSessionSerializer, ProductRecommendationSerializer, ProductSearchSerializer,
    CustomerVisitSerializer
)
from products.models import Product


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by('-created_at')
    serializer_class = CustomerSerializer

    @action(detail=True, methods=['get'])
    def order_history(self, request, pk=None):
        """获取客户的订单历史"""
        customer = self.get_object()
        orders = SalesOrder.objects.filter(customer=customer).order_by('-created_at')
        serializer = SalesOrderSerializer(orders, many=True)
        return Response(serializer.data)


class CustomerVisitViewSet(viewsets.ModelViewSet):
    queryset = CustomerVisit.objects.select_related('customer', 'created_by').all()
    serializer_class = CustomerVisitSerializer

    def get_queryset(self):
        queryset = self.queryset
        params = self.request.query_params
        search = params.get('search', '').strip()
        visit_type = params.get('visit_type', '').strip()
        start_date = params.get('start_date', '').strip()
        end_date = params.get('end_date', '').strip()

        if search:
            queryset = queryset.filter(
                Q(customer__nickname__icontains=search) |
                Q(customer__phone__icontains=search) |
                Q(note__icontains=search)
            )

        if visit_type in ('visit', 'followup'):
            queryset = queryset.filter(visit_type=visit_type)

        if start_date:
            queryset = queryset.filter(visit_date__gte=start_date)

        if end_date:
            queryset = queryset.filter(visit_date__lte=end_date)

        return queryset.order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class SalesOrderViewSet(viewsets.ModelViewSet):
    queryset = SalesOrder.objects.all().order_by('-created_at')
    serializer_class = SalesOrderSerializer

    def get_queryset(self):
        qs = SalesOrder.objects.select_related('customer', 'created_by').prefetch_related('items__product').order_by('-created_at')
        params = self.request.query_params

        # 综合搜索：订单号、客户姓名/昵称/手机号、包含某产品的订单
        search = (params.get('search') or '').strip()
        if search:
            qs = qs.filter(
                Q(order_number__icontains=search) |
                Q(customer__nickname__icontains=search) |
                Q(customer__phone__icontains=search) |
                Q(items__product__name__icontains=search) |
                Q(items__product__product_code__icontains=search) |
                Q(package_combination__icontains=search)
            ).distinct()

        # 交付时间：delivery_start / delivery_end (YYYY-MM-DD)，或快捷 delivery=today|week|month
        delivery = (params.get('delivery') or '').strip().lower()
        delivery_start = (params.get('delivery_start') or '').strip()
        delivery_end = (params.get('delivery_end') or '').strip()
        if delivery in ('today', '今天'):
            today = timezone.now().date()
            qs = qs.filter(delivery_date=today)
        elif delivery in ('week', '7', '最近7天'):
            end = timezone.now().date()
            start = end - timedelta(days=7)
            qs = qs.filter(delivery_date__gte=start, delivery_date__lte=end)
        elif delivery in ('month', '3month', '3', '最近3个月'):
            end = timezone.now().date()
            start = end - timedelta(days=90)
            qs = qs.filter(delivery_date__gte=start, delivery_date__lte=end)
        else:
            if delivery_start:
                qs = qs.filter(delivery_date__gte=delivery_start)
            if delivery_end:
                qs = qs.filter(delivery_date__lte=delivery_end)

        # 签单员（创建人）
        created_by = (params.get('created_by') or '').strip()
        if created_by:
            try:
                qs = qs.filter(created_by_id=int(created_by))
            except ValueError:
                pass

        # 订单状态
        status_filter = (params.get('status') or '').strip()
        if status_filter:
            qs = qs.filter(status=status_filter)

        return qs

    @action(detail=False, methods=['get'])
    def salespersons(self, request):
        """订单中心筛选用：返回有签单记录的签单员列表"""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user_ids = SalesOrder.objects.values_list('created_by_id', flat=True).distinct()
        users = list(User.objects.filter(id__in=user_ids).values('id', 'username').order_by('username'))
        return Response(users)

    def create(self, request, *args, **kwargs):
        # 预处理多张合同图片，避免序列化器验证失败
        contract_files = list(request.FILES.getlist('contract_images'))
        if not contract_files and request.FILES.get('contract_image'):
            contract_files = [request.FILES.get('contract_image')]
        saved_paths = []
        for f in contract_files:
            if f:
                name = getattr(f, 'name', f'contract_{id(f)}.jpg') or 'contract.jpg'
                base, ext = os.path.splitext(name)
                if not ext:
                    ext = '.jpg'
                path = default_storage.save(f'contracts/{base}_{id(f)}{ext}', f)
                saved_paths.append(path)
        data = request.data.copy()
        if hasattr(data, '_mutable'):
            data._mutable = True
        if 'contract_images' in data:
            del data['contract_images']
        if 'contract_image' in data:
            del data['contract_image']
        if saved_paths:
            data['contract_images'] = json.dumps(saved_paths)
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['post'])
    def quick_sale(self, request):
        """
        快速销售 - 简化版订单创建
        """
        try:
            with transaction.atomic():
                # 处理客户信息
                customer_data = request.data.get('customer', {})
                customer_serializer = CustomerSerializer(data=customer_data)
                if customer_serializer.is_valid():
                    customer = customer_serializer.save()
                else:
                    return Response(customer_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

                # 创建订单
                order_data = {
                    'customer': customer.id,
                    'customer_data': customer_data,
                    'cart_items': request.data.get('items', []),
                    'created_by': request.user.id
                }
                serializer = self.get_serializer(data=order_data)
                if serializer.is_valid():
                    order = serializer.save()
                    return Response(SalesOrderSerializer(order).data, status=status.HTTP_201_CREATED)
                else:
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def today_stats(self, request):
        """
        今日销售统计
        """
        today = timezone.now().date()
        today_start = timezone.make_aware(datetime.combine(today, datetime.min.time()))
        today_end = timezone.make_aware(datetime.combine(today, datetime.max.time()))

        # 今日订单统计
        today_orders = SalesOrder.objects.filter(
            created_at__range=[today_start, today_end],
            status__in=['confirmed', 'paid', 'delivered', 'completed']
        )

        total_orders = today_orders.count()
        total_amount = today_orders.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        total_quantity = OrderItem.objects.filter(
            order__in=today_orders
        ).aggregate(Sum('quantity'))['quantity__sum'] or 0

        # 热门商品
        popular_products = OrderItem.objects.filter(
            order__in=today_orders
        ).values(
            'product__name', 'product__product_code'
        ).annotate(
            total_sold=Sum('quantity')
        ).order_by('-total_sold')[:5]

        return Response({
            'date': today,
            'total_orders': total_orders,
            'total_amount': float(total_amount),
            'total_quantity': total_quantity,
            'popular_products': list(popular_products)
        })

    @action(detail=True, methods=['get'])
    def salesperson_stats(self, request, pk=None):
        """
        销售员统计
        """
        from django.contrib.auth import get_user_model
        User = get_user_model()
        salesperson = get_object_or_404(User, pk=pk)

        # 本月统计
        today = timezone.now().date()
        month_start = today.replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)

        month_orders = SalesOrder.objects.filter(
            created_by=salesperson,
            created_at__range=[
                timezone.make_aware(datetime.combine(month_start, datetime.min.time())),
                timezone.make_aware(datetime.combine(month_end, datetime.max.time()))
            ],
            status__in=['confirmed', 'paid', 'delivered', 'completed']
        )

        month_stats = {
            'order_count': month_orders.count(),
            'total_amount': float(month_orders.aggregate(Sum('total_amount'))['total_amount__sum'] or 0),
            'salesperson': salesperson.username
        }

        return Response(month_stats)

    @action(detail=False, methods=['get'])
    def get_recommendations(self, request):
        """
        获取商品推荐
        """
        cart_items = request.GET.get('cart_items', '[]')
        customer_type = request.GET.get('customer_type', 'retail')

        try:
            cart_data = json.loads(cart_items)
            product_ids = [item.get('product_id') for item in cart_data if item.get('product_id')]

            # 简单的推荐逻辑：基于类别和价格区间
            recommendations = Product.objects.filter(
                is_active=True,
                stock_quantity__gt=0
            ).exclude(
                id__in=product_ids
            )[:10]

            serializer = ProductSearchSerializer(recommendations, many=True, context={'request': request})
            return Response(serializer.data)

        except json.JSONDecodeError:
            return Response([])


class SalesSessionViewSet(viewsets.ModelViewSet):
    queryset = SalesSession.objects.all().order_by('-created_at')
    serializer_class = SalesSessionSerializer

    def perform_create(self, serializer):
        import uuid
        session_id = str(uuid.uuid4())
        serializer.save(session_id=session_id, created_by=self.request.user)

    @action(detail=False, methods=['get'])
    def get_by_id(self, request):
        """
        根据session_id获取会话
        """
        session_id = request.GET.get('session_id')
        if not session_id:
            return Response({'error': 'session_id required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            session = SalesSession.objects.get(session_id=session_id)
            serializer = self.get_serializer(session)
            return Response(serializer.data)
        except SalesSession.DoesNotExist:
            return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['patch'])
    def update_cart(self, request, pk=None):
        """
        更新购物车
        """
        session = self.get_object()
        cart_items = request.data.get('cart_items', [])
        total_amount = request.data.get('total_amount', 0)

        session.cart_items = cart_items
        session.total_amount = total_amount
        session.save()

        serializer = self.get_serializer(session)
        return Response(serializer.data)

    @action(detail=True, methods=['patch'])
    def update_customer(self, request, pk=None):
        """
        更新客户信息
        """
        session = self.get_object()
        customer_data = request.data.get('customer_data', {})

        session.customer_data = customer_data
        session.save()

        serializer = self.get_serializer(session)
        return Response(serializer.data)


class ProductRecommendationViewSet(viewsets.ModelViewSet):
    queryset = ProductRecommendation.objects.filter(is_active=True)
    serializer_class = ProductRecommendationSerializer


class ProductSearchView(APIView):
    """
    商品搜索视图 - 支持图片下拉选择
    """

    def get(self, request):
        search_query = request.GET.get('search', '').strip()
        category_id = request.GET.get('category_id')
        in_stock_only = request.GET.get('in_stock_only', 'false').lower() == 'true'

        # 构建查询条件
        query = Q(is_active=True)

        if search_query:
            query &= (
                    Q(name__icontains=search_query) |
                    Q(product_code__icontains=search_query) |
                    Q(description__icontains=search_query) |
                    Q(specification__icontains=search_query)
            )

        if category_id:
            query &= Q(category_id=category_id)

        if in_stock_only:
            query &= Q(stock_quantity__gt=0)

        # 执行查询
        products = Product.objects.filter(query).order_by('-stock_quantity', 'name')[:50]

        # 序列化数据
        serializer = ProductSearchSerializer(products, many=True, context={'request': request})

        return Response({
            'count': products.count(),
            'results': serializer.data
        })