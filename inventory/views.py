import csv
import re
from datetime import datetime, timedelta
from collections import defaultdict

from django.db import transaction
from django.db.models import Q, Sum, F
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from categories.models import Category
from inventory.models import StockMove, StockLock, PurchaseOrder, PurchaseItem, ProductionOrder
from inventory.serializers import (
    StockMoveSerializer, StockLockSerializer,
    PurchaseOrderSerializer, PurchaseItemSerializer, ProductionOrderSerializer
)
from products.models import Product, ProductComposition
from sales.models import SalesOrder


class StockMoveViewSet(viewsets.ModelViewSet):
    queryset = StockMove.objects.select_related(
        'product', 'created_by', 'purchase_item', 'purchase_item__purchase_order'
    ).all()
    serializer_class = StockMoveSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = self.queryset
        params = self.request.query_params

        product_term = params.get('product', '').strip()
        operator_term = params.get('operator', '').strip()
        search_term = params.get('search', '').strip()
        move_type = params.get('move_type', '').strip()
        start_date = params.get('start_date', '').strip()
        end_date = params.get('end_date', '').strip()

        if product_term:
            queryset = queryset.filter(
                Q(product__name__icontains=product_term) |
                Q(product__product_code__icontains=product_term)
            )

        if operator_term:
            queryset = queryset.filter(created_by__username__icontains=operator_term)

        if search_term:
            queryset = queryset.filter(
                Q(product__name__icontains=search_term) |
                Q(product__product_code__icontains=search_term) |
                Q(note__icontains=search_term) |
                Q(location__icontains=search_term)
            )

        if move_type in ('inbound', 'outbound'):
            queryset = queryset.filter(move_type=move_type)

        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)

        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)

        return queryset.order_by('-created_at')

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            product = Product.objects.select_for_update().get(id=serializer.validated_data['product'].id)
            quantity = serializer.validated_data['quantity']
            move_type = serializer.validated_data['move_type']
            location = (serializer.validated_data.get('location') or '').strip()

            before_stock = product.stock_quantity
            if move_type == 'inbound':
                after_stock = before_stock + quantity
            else:
                if before_stock < quantity:
                    return Response(
                        {'detail': 'Insufficient stock'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                after_stock = before_stock - quantity

            product.stock_quantity = after_stock
            if location:
                product.storage_location = location
            product.save()

            purchase_item = serializer.validated_data.get('purchase_item')
            move = StockMove.objects.create(
                product=product,
                move_type=move_type,
                quantity=quantity,
                location=location,
                note=serializer.validated_data.get('note', ''),
                before_stock=before_stock,
                after_stock=after_stock,
                created_by=request.user,
                purchase_item=purchase_item
            )
            if move_type == 'inbound' and purchase_item:
                purchase_item.received_qty = (purchase_item.received_qty or 0) + quantity
                purchase_item.save()
                po = purchase_item.purchase_order
                if po and po.status == 'ordered':
                    all_full = all(
                        it.received_qty >= it.required_qty
                        for it in po.items.all()
                    )
                    if all_full:
                        po.status = 'received'
                        po.save(update_fields=['status', 'updated_at'])

        output = self.get_serializer(move)
        return Response(output.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def export(self, request):
        queryset = self.get_queryset()
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="stock_moves.csv"'

        field_map = {
            'created_at': ('created_at', lambda m: m.created_at.strftime('%Y-%m-%d %H:%M:%S')),
            'product_code': ('product_code', lambda m: m.product.product_code),
            'product_name': ('product_name', lambda m: m.product.name),
            'move_type': ('move_type', lambda m: m.move_type),
            'quantity': ('quantity', lambda m: m.quantity),
            'before_stock': ('before_stock', lambda m: m.before_stock),
            'after_stock': ('after_stock', lambda m: m.after_stock),
            'location': ('location', lambda m: m.location),
            'note': ('note', lambda m: m.note),
            'created_by': ('created_by', lambda m: m.created_by.username),
        }

        requested = request.query_params.get('fields', '').strip()
        if requested:
            requested_fields = [f.strip() for f in requested.split(',') if f.strip()]
            fields = [field_map[f] for f in requested_fields if f in field_map]
        else:
            fields = list(field_map.values())

        if not fields:
            fields = list(field_map.values())

        writer = csv.writer(response)
        writer.writerow([label for label, _ in fields])

        for move in queryset:
            writer.writerow([getter(move) for _, getter in fields])

        return response


class StockLockViewSet(viewsets.ModelViewSet):
    """库存锁定管理"""
    queryset = StockLock.objects.select_related('order', 'product', 'created_by').all()
    serializer_class = StockLockSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = self.queryset
        params = self.request.query_params

        order_id = params.get('order', '').strip()
        status_filter = params.get('status', '').strip()

        if order_id:
            queryset = queryset.filter(order_id=order_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        return queryset.order_by('-created_at')

    @action(detail=False, methods=['post'], url_path='lock-order')
    def lock_order(self, request):
        """根据订单锁定库存，返回锁定结果和缺货明细"""
        order_id = request.data.get('order_id')
        if not order_id:
            return Response({'detail': '缺少 order_id'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            order = SalesOrder.objects.prefetch_related('items__product').get(id=order_id)
        except SalesOrder.DoesNotExist:
            return Response({'detail': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)

        # 收集订单需求：优先用 items，回退到 package_combination
        demands = []
        if order.items.exists():
            for item in order.items.select_related('product'):
                demands.append({
                    'product': item.product,
                    'product_name': item.product.name if item.product else (item.product_name if hasattr(item, 'product_name') else ''),
                    'specification': item.specification or '',
                    'required_qty': item.quantity,
                })
        elif order.package_combination:
            for combo in order.package_combination:
                product_id = combo.get('product_id') or combo.get('product')
                product = None
                if product_id:
                    try:
                        product = Product.objects.get(id=product_id)
                    except Product.DoesNotExist:
                        pass
                if not product:
                    # 按名称查找
                    name = combo.get('name', '')
                    if name:
                        product = Product.objects.filter(name=name).first()
                if product:
                    demands.append({
                        'product': product,
                        'product_name': combo.get('name', product.name),
                        'specification': combo.get('specification', ''),
                        'required_qty': combo.get('quantity', 1),
                    })

        if not demands:
            return Response({'detail': '订单无商品明细'}, status=status.HTTP_400_BAD_REQUEST)

        locks = []
        shortages = []

        with transaction.atomic():
            # 先释放此订单已有的锁定（恢复库存）
            old_locks = StockLock.objects.filter(order=order, status='locked').select_related('product')
            for old_lock in old_locks:
                prod = Product.objects.select_for_update().get(id=old_lock.product_id)
                prod.stock_quantity += old_lock.locked_qty
                prod.save()
                old_lock.status = 'released'
                old_lock.save()

            for demand in demands:
                # 用 select_for_update 锁行，保证并发安全
                product = Product.objects.select_for_update().get(id=demand['product'].id)
                required = demand['required_qty']
                current_stock = product.stock_quantity
                locked = min(required, current_stock)
                shortage = max(0, required - current_stock)

                # 实际扣减库存
                product.stock_quantity = current_stock - locked
                product.save()

                lock = StockLock.objects.create(
                    order=order,
                    product=product,
                    product_name=demand['product_name'],
                    specification=demand['specification'],
                    required_qty=required,
                    locked_qty=locked,
                    shortage_qty=shortage,
                    status='locked',
                    created_by=request.user,
                )
                locks.append(lock)
                if shortage > 0:
                    shortages.append(lock)

        result = StockLockSerializer(locks, many=True).data
        return Response({
            'locks': result,
            'total_items': len(locks),
            'shortage_items': len(shortages),
            'order_number': order.order_number,
            'order_notes': order.notes or '',
        })

    @action(detail=False, methods=['post'], url_path='release-order')
    def release_order(self, request):
        """释放订单的库存锁定，恢复被锁定的库存"""
        order_id = request.data.get('order_id')
        if not order_id:
            return Response({'detail': '缺少 order_id'}, status=status.HTTP_400_BAD_REQUEST)

        count = 0
        with transaction.atomic():
            locked_items = StockLock.objects.filter(
                order_id=order_id, status='locked'
            ).select_related('product')

            for lock in locked_items:
                # 恢复库存
                product = Product.objects.select_for_update().get(id=lock.product_id)
                product.stock_quantity += lock.locked_qty
                product.save()
                lock.status = 'released'
                lock.save()
                count += 1

        return Response({'released': count})

    @action(detail=False, methods=['get'], url_path='weekly-summary')
    def weekly_summary(self, request):
        """按周数汇总库存锁定缺料数据（按订单交付时间筛选）
        参数: weeks=1/2/3/4 (默认1)
        逻辑: 筛选 交付时间 在未来 N 周内的订单的缺货锁定
        返回:
          - customer_table: 按客户维度 (客户昵称、缺料明细、订单备注)
          - material_table: 按物料汇总维度 (物料名称、总缺货数、涉及客户)
        """
        weeks = int(request.query_params.get('weeks', 1))
        if weeks < 1:
            weeks = 1
        if weeks > 26:
            weeks = 26

        # 按交付时间：今天 ~ 未来 N 周内要交付的订单
        today = timezone.now().date()
        end_date = today + timedelta(weeks=weeks)

        # 获取交付时间在范围内的订单的缺货锁定
        locks = StockLock.objects.filter(
            status='locked',
            shortage_qty__gt=0,
            order__delivery_date__gte=today,
            order__delivery_date__lte=end_date,
        ).select_related('order', 'order__customer', 'product')

        # ===== 表格1: 按客户维度 =====
        customer_map = {}  # order_id -> { customer_name, order_number, notes, items }
        for lock in locks:
            oid = lock.order_id
            if oid not in customer_map:
                order = lock.order
                customer_name = ''
                if order and order.customer:
                    customer_name = order.customer.nickname or ''
                customer_map[oid] = {
                    'order_id': oid,
                    'order_number': order.order_number if order else '',
                    'customer_name': customer_name or '散客',
                    'order_notes': order.notes if order else '',
                    'delivery_date': order.delivery_date.strftime('%Y-%m-%d') if order and order.delivery_date else '',
                    'items': [],
                    'sort_key': (order.delivery_date or timezone.now().date()).isoformat() if order else '',
                }
            customer_map[oid]['items'].append({
                'product_name': lock.product_name,
                'product_code': lock.product.product_code if lock.product else '',
                'specification': lock.specification,
                'required_qty': lock.required_qty,
                'locked_qty': lock.locked_qty,
                'shortage_qty': lock.shortage_qty,
            })

        customer_table = sorted(customer_map.values(), key=lambda x: x['sort_key'])
        for row in customer_table:
            row.pop('sort_key', None)

        # ===== 表格2: 按物料汇总维度 =====
        material_map = {}  # product_id -> { product_name, total_shortage, customers }
        for lock in locks:
            pid = lock.product_id
            if pid not in material_map:
                material_map[pid] = {
                    'product_id': pid,
                    'product_name': lock.product_name,
                    'product_code': lock.product.product_code if lock.product else '',
                    'specification': lock.specification,
                    'total_shortage': 0,
                    'total_required': 0,
                    'customers': [],
                    'customer_set': set(),
                }
            material_map[pid]['total_shortage'] += lock.shortage_qty
            material_map[pid]['total_required'] += lock.required_qty
            cid = lock.order.customer_id if lock.order and lock.order.customer_id else lock.order_id
            cname = ''
            if lock.order and lock.order.customer:
                cname = lock.order.customer.nickname or '散客'
            else:
                cname = '散客'
            if cid not in material_map[pid]['customer_set']:
                material_map[pid]['customer_set'].add(cid)
                material_map[pid]['customers'].append({
                    'id': cid,
                    'name': cname,
                    'shortage_qty': lock.shortage_qty,
                })
            else:
                for c in material_map[pid]['customers']:
                    if c['id'] == cid:
                        c['shortage_qty'] += lock.shortage_qty
                        break

        # 两客户及以上共同缺
        material_table = []
        material_table_all = []  # 全部缺料（含单客户）
        sorted_materials = sorted(material_map.values(), key=lambda x: x['total_shortage'], reverse=True)
        for m in sorted_materials:
            m_copy = {k: v for k, v in m.items() if k != 'customer_set'}
            m_copy['customer_count'] = len(m['customer_set'])
            material_table_all.append(m_copy)
            if len(m['customer_set']) >= 2:
                material_table.append(m_copy)

        return Response({
            'weeks': weeks,
            'start_date': today.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
            'customer_table': customer_table,
            'material_table': material_table,
            'material_table_all': material_table_all,
        })

    @action(detail=False, methods=['get'], url_path='export-weekly-excel')
    def export_weekly_excel(self, request):
        """导出按周数汇总的采购 Excel 文件"""
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        from io import BytesIO

        weeks = int(request.query_params.get('weeks', 1))
        if weeks < 1:
            weeks = 1
        if weeks > 26:
            weeks = 26

        today = timezone.now().date()
        end_date = today + timedelta(weeks=weeks)
        week_label = f'{weeks}周' if weeks <= 3 else '1个月' if weeks == 4 else '2个月' if weeks == 8 else '3个月' if weeks == 12 else '半年' if weeks == 26 else f'{weeks}周'

        locks = StockLock.objects.filter(
            status='locked',
            shortage_qty__gt=0,
            order__delivery_date__gte=today,
            order__delivery_date__lte=end_date,
        ).select_related('order', 'order__customer', 'product')

        # 构建数据 (复用 weekly_summary 的逻辑)
        customer_map = {}
        material_map = {}
        for lock in locks:
            oid = lock.order_id
            if oid not in customer_map:
                order = lock.order
                cname = ''
                if order and order.customer:
                    cname = order.customer.nickname or ''
                customer_map[oid] = {
                    'order_number': order.order_number if order else '',
                    'customer_name': cname or '散客',
                    'delivery_date': order.delivery_date.strftime('%Y-%m-%d') if order and order.delivery_date else '',
                    'order_notes': order.notes if order else '',
                    'items': [],
                    'sort_key': (order.delivery_date or today).isoformat() if order else '',
                }
            customer_map[oid]['items'].append({
                'product_name': lock.product_name,
                'product_code': lock.product.product_code if lock.product else '',
                'specification': lock.specification,
                'required_qty': lock.required_qty,
                'shortage_qty': lock.shortage_qty,
            })

            pid = lock.product_id
            if pid not in material_map:
                material_map[pid] = {
                    'product_name': lock.product_name,
                    'product_code': lock.product.product_code if lock.product else '',
                    'specification': lock.specification,
                    'total_shortage': 0,
                    'customer_ids': set(),
                    'customers_list': [],
                }
            material_map[pid]['total_shortage'] += lock.shortage_qty
            cid = lock.order.customer_id if lock.order and lock.order.customer_id else lock.order_id
            cname = ''
            if lock.order and lock.order.customer:
                cname = lock.order.customer.nickname or '散客'
            else:
                cname = '散客'
            if cid not in material_map[pid]['customer_ids']:
                material_map[pid]['customer_ids'].add(cid)
                material_map[pid]['customers_list'].append({'id': cid, 'name': cname, 'qty': lock.shortage_qty})
            else:
                for c in material_map[pid]['customers_list']:
                    if c['id'] == cid:
                        c['qty'] += lock.shortage_qty
                        break

        # ===== 创建 Excel =====
        wb = Workbook()

        # 样式定义
        header_font = Font(name='微软雅黑', bold=True, size=11, color='FFFFFF')
        header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        header_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
        title_font = Font(name='微软雅黑', bold=True, size=14, color='1F4E79')
        cell_font = Font(name='微软雅黑', size=10)
        cell_align = Alignment(vertical='top', wrap_text=True)
        center_align = Alignment(horizontal='center', vertical='top', wrap_text=True)
        thin_border = Border(
            left=Side(style='thin', color='D9E2F3'),
            right=Side(style='thin', color='D9E2F3'),
            top=Side(style='thin', color='D9E2F3'),
            bottom=Side(style='thin', color='D9E2F3'),
        )
        alt_fill = PatternFill(start_color='F2F7FB', end_color='F2F7FB', fill_type='solid')
        shortage_font = Font(name='微软雅黑', size=10, color='FF0000', bold=True)

        # ===== Sheet1: 客户缺料明细 =====
        ws1 = wb.active
        ws1.title = '客户缺料明细'

        # 标题行
        ws1.merge_cells('A1:F1')
        ws1['A1'] = f'客户缺料明细 (交付时间 {week_label}: {today.strftime("%m/%d")} ~ {end_date.strftime("%m/%d")})'
        ws1['A1'].font = title_font
        ws1['A1'].alignment = Alignment(horizontal='left', vertical='center')
        ws1.row_dimensions[1].height = 32

        # 表头
        headers1 = ['客户昵称', '订单号', '交付日期', '缺料物料', '缺货数量', '订单备注']
        for col, h in enumerate(headers1, 1):
            cell = ws1.cell(row=3, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_align
            cell.border = thin_border
        ws1.row_dimensions[3].height = 28

        sorted_customers = sorted(customer_map.values(), key=lambda x: x.get('sort_key', ''))
        row = 4
        for idx, cdata in enumerate(sorted_customers):
            start_row = row
            for item in cdata['items']:
                ws1.cell(row=row, column=1, value=cdata['customer_name']).font = Font(name='微软雅黑', size=10, bold=True)
                ws1.cell(row=row, column=2, value=cdata['order_number']).font = cell_font
                ws1.cell(row=row, column=3, value=cdata['delivery_date']).font = cell_font
                name_str = item['product_name']
                if item['specification']:
                    name_str += f" ({item['specification']})"
                ws1.cell(row=row, column=4, value=name_str).font = cell_font
                qty_cell = ws1.cell(row=row, column=5, value=item['shortage_qty'])
                qty_cell.font = shortage_font
                qty_cell.alignment = center_align
                ws1.cell(row=row, column=6, value=cdata['order_notes']).font = cell_font

                for c in range(1, 7):
                    ws1.cell(row=row, column=c).border = thin_border
                    ws1.cell(row=row, column=c).alignment = cell_align if c != 5 else center_align
                    if idx % 2 == 1:
                        ws1.cell(row=row, column=c).fill = alt_fill
                row += 1

            # 合并客户、订单号、交付日期、备注列
            if len(cdata['items']) > 1:
                ws1.merge_cells(start_row=start_row, start_column=1, end_row=row - 1, end_column=1)
                ws1.merge_cells(start_row=start_row, start_column=2, end_row=row - 1, end_column=2)
                ws1.merge_cells(start_row=start_row, start_column=3, end_row=row - 1, end_column=3)
                ws1.merge_cells(start_row=start_row, start_column=6, end_row=row - 1, end_column=6)

        # 列宽
        ws1.column_dimensions['A'].width = 14
        ws1.column_dimensions['B'].width = 16
        ws1.column_dimensions['C'].width = 12
        ws1.column_dimensions['D'].width = 30
        ws1.column_dimensions['E'].width = 10
        ws1.column_dimensions['F'].width = 36

        # ===== Sheet2: 物料采购汇总 =====
        ws2 = wb.create_sheet('物料采购汇总')

        ws2.merge_cells('A1:E1')
        ws2['A1'] = f'物料采购汇总-两客户及以上共同缺 (交付时间 {week_label}: {today.strftime("%m/%d")} ~ {end_date.strftime("%m/%d")})'
        ws2['A1'].font = title_font
        ws2['A1'].alignment = Alignment(horizontal='left', vertical='center')
        ws2.row_dimensions[1].height = 32

        headers2 = ['序号', '物料名称', '产品编码', '总缺货数', '涉及客户 (各缺数量)']
        for col, h in enumerate(headers2, 1):
            cell = ws2.cell(row=3, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_align
            cell.border = thin_border
        ws2.row_dimensions[3].height = 28

        all_sorted = sorted(material_map.values(), key=lambda x: x['total_shortage'], reverse=True)
        sorted_materials = [m for m in all_sorted if len(m['customer_ids']) >= 2]
        for idx, mdata in enumerate(sorted_materials):
            r = idx + 4
            ws2.cell(row=r, column=1, value=idx + 1).font = cell_font
            ws2.cell(row=r, column=1).alignment = center_align

            name_str = mdata['product_name']
            if mdata['specification']:
                name_str += f" ({mdata['specification']})"
            ws2.cell(row=r, column=2, value=name_str).font = cell_font

            ws2.cell(row=r, column=3, value=mdata['product_code']).font = cell_font

            qty_cell = ws2.cell(row=r, column=4, value=mdata['total_shortage'])
            qty_cell.font = shortage_font
            qty_cell.alignment = center_align

            customer_str = '、'.join([f"{c['name']}({c['qty']})" for c in mdata['customers_list']])
            ws2.cell(row=r, column=5, value=customer_str).font = cell_font

            for c in range(1, 6):
                ws2.cell(row=r, column=c).border = thin_border
                if idx % 2 == 1:
                    ws2.cell(row=r, column=c).fill = alt_fill

        ws2.column_dimensions['A'].width = 6
        ws2.column_dimensions['B'].width = 30
        ws2.column_dimensions['C'].width = 16
        ws2.column_dimensions['D'].width = 10
        ws2.column_dimensions['E'].width = 40

        # ===== Sheet3: 全部缺料汇总 =====
        ws3 = wb.create_sheet('全部缺料汇总')
        ws3.merge_cells('A1:F1')
        ws3['A1'] = f'全部缺料汇总 (交付时间 {week_label}: {today.strftime("%m/%d")} ~ {end_date.strftime("%m/%d")})'
        ws3['A1'].font = title_font
        ws3['A1'].alignment = Alignment(horizontal='left', vertical='center')
        ws3.row_dimensions[1].height = 32

        headers3 = ['序号', '物料名称', '产品编码', '客户数', '总缺货数', '涉及客户 (各缺数量)']
        for col, h in enumerate(headers3, 1):
            cell = ws3.cell(row=3, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_align
            cell.border = thin_border
        ws3.row_dimensions[3].height = 28

        for idx, mdata in enumerate(all_sorted):
            r = idx + 4
            ws3.cell(row=r, column=1, value=idx + 1).font = cell_font
            ws3.cell(row=r, column=1).alignment = center_align
            name_str = mdata['product_name']
            if mdata['specification']:
                name_str += f" ({mdata['specification']})"
            ws3.cell(row=r, column=2, value=name_str).font = cell_font
            ws3.cell(row=r, column=3, value=mdata['product_code']).font = cell_font
            ws3.cell(row=r, column=4, value=len(mdata['customer_ids'])).font = cell_font
            ws3.cell(row=r, column=4).alignment = center_align
            qty_cell = ws3.cell(row=r, column=5, value=mdata['total_shortage'])
            qty_cell.font = shortage_font
            qty_cell.alignment = center_align
            customer_str = '、'.join([f"{c['name']}({c['qty']})" for c in mdata['customers_list']])
            ws3.cell(row=r, column=6, value=customer_str).font = cell_font
            for c in range(1, 7):
                ws3.cell(row=r, column=c).border = thin_border
                if idx % 2 == 1:
                    ws3.cell(row=r, column=c).fill = alt_fill

        ws3.column_dimensions['A'].width = 6
        ws3.column_dimensions['B'].width = 30
        ws3.column_dimensions['C'].width = 16
        ws3.column_dimensions['D'].width = 8
        ws3.column_dimensions['E'].width = 10
        ws3.column_dimensions['F'].width = 40

        # 输出
        buf = BytesIO()
        wb.save(buf)
        buf.seek(0)

        filename = f'purchase_summary_{week_label}_{today.strftime("%Y%m%d")}.xlsx'
        response = HttpResponse(
            buf.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response


class ProductionOrderViewSet(viewsets.ModelViewSet):
    """生产管理：已到货采购单进入备料/生产，可登记损坏与空包，完成后提醒仓管出库与库存调整"""
    queryset = ProductionOrder.objects.filter(
        purchase_order__status='received'
    ).select_related('purchase_order', 'purchase_order__order', 'purchase_order__order__customer').prefetch_related(
        'purchase_order__items__product'
    ).order_by('-created_at')
    serializer_class = ProductionOrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'patch', 'head', 'options']

    def get_queryset(self):
        return self.queryset

    def list(self, request, *args, **kwargs):
        received_pos = PurchaseOrder.objects.filter(status='received')
        for po in received_pos:
            ProductionOrder.objects.get_or_create(purchase_order=po, defaults={'status': 'pending'})
        return super().list(request, *args, **kwargs)

    def perform_update(self, serializer):
        from django.utils import timezone
        obj = serializer.save()
        if obj.status == 'completed' and not obj.completed_at:
            obj.completed_at = timezone.now()
            obj.save(update_fields=['completed_at'])

    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)


class PurchaseItemViewSet(viewsets.ModelViewSet):
    """采购明细：仅支持按 id 更新物流单号（供物流管理/供应商填写）"""
    queryset = PurchaseItem.objects.select_related('purchase_order').all()
    serializer_class = PurchaseItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'patch', 'head', 'options']

    def partial_update(self, request, *args, **kwargs):
        """只允许更新 tracking_number、express_company"""
        item = self.get_object()
        tn = (request.data.get('tracking_number') or '').strip()
        ec = (request.data.get('express_company') or '').strip()
        item.tracking_number = tn
        item.express_company = ec
        item.save()
        return Response(PurchaseItemSerializer(item).data)


class PurchaseOrderViewSet(viewsets.ModelViewSet):
    """采购单管理"""
    queryset = PurchaseOrder.objects.select_related('order', 'order__customer', 'created_by').prefetch_related('items__product', 'shipment_photos').all()
    serializer_class = PurchaseOrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = self.queryset
        params = self.request.query_params

        status_filter = params.get('status', '').strip()
        order_id = params.get('order', '').strip()

        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if order_id:
            queryset = queryset.filter(order_id=order_id)

        return queryset.order_by('-created_at')

    @action(detail=False, methods=['get'], url_path='open-items-for-inbound')
    def open_items_for_inbound(self, request):
        """入库时可选关联的采购项：已下单且未收齐（received_qty < required_qty），按商品筛选。GET ?product=123&spec=xxx"""
        product_id = request.query_params.get('product', '').strip()
        spec = request.query_params.get('spec', '').strip()
        if not product_id:
            return Response({'detail': '缺少 product'}, status=status.HTTP_400_BAD_REQUEST)
        qs = PurchaseItem.objects.filter(
            purchase_order__status='ordered',
            product_id=product_id
        ).filter(received_qty__lt=F('required_qty')).select_related('purchase_order')
        if spec is not None and spec != '':
            qs = qs.filter(specification=spec)
        out = [
            {
                'id': it.id,
                'product_name': it.product_name,
                'specification': it.specification or '',
                'required_qty': it.required_qty,
                'received_qty': it.received_qty or 0,
                'shortage_qty': it.required_qty - (it.received_qty or 0),
                'purchase_number': it.purchase_order.purchase_number,
                'purchase_order_id': it.purchase_order_id,
            }
            for it in qs.order_by('purchase_order__created_at')[:50]
        ]
        return Response(out)

    @action(detail=False, methods=['post'], url_path='generate-from-locks')
    def generate_from_locks(self, request):
        """从库存锁定的缺货明细生成采购单（同一订单不可重复生成）"""
        order_id = request.data.get('order_id')
        if not order_id:
            return Response({'detail': '缺少 order_id'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            order = SalesOrder.objects.get(id=order_id)
        except SalesOrder.DoesNotExist:
            return Response({'detail': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)

        # 检查是否已存在未取消的采购单
        existing_po = PurchaseOrder.objects.filter(
            order=order
        ).exclude(status='cancelled').first()

        if existing_po:
            return Response(
                {'detail': f'该订单已有采购单 {existing_po.purchase_number}，如需重新生成请先取消原采购单'},
                status=status.HTTP_400_BAD_REQUEST
            )

        shortages = StockLock.objects.filter(
            order=order, status='locked', shortage_qty__gt=0
        ).select_related('product')

        if not shortages.exists():
            return Response({'detail': '该订单无缺货商品'}, status=status.HTTP_400_BAD_REQUEST)

        # 生成采购单号
        now = datetime.now()
        purchase_number = f"PO{now.strftime('%Y%m%d%H%M%S')}"

        with transaction.atomic():
            po = PurchaseOrder.objects.create(
                purchase_number=purchase_number,
                order=order,
                order_note=order.notes or '',
                status='pending',
                note=f"由订单 {order.order_number} 缺货自动生成",
                created_by=request.user,
            )

            for lock in shortages:
                PurchaseItem.objects.create(
                    purchase_order=po,
                    product=lock.product,
                    product_name=lock.product_name,
                    specification=lock.specification,
                    required_qty=lock.shortage_qty,
                    note=f"订单 {order.order_number} 需求{lock.required_qty}，库存不足缺{lock.shortage_qty}",
                )

        result = PurchaseOrderSerializer(po).data
        return Response(result, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['patch'], url_path='update-status')
    def update_status(self, request, pk=None):
        """更新采购单状态。
        - 标记已下单：可传 items: [{ id, tracking_number, express_company }]。
        - 确认到货：传 items: [{ id, received_qty }]，更新每项实收数；若存在 received_qty < required_qty 则保持「已下单」供采购补采，全部收齐才改为「已到货」。
        """
        po = self.get_object()
        new_status = request.data.get('status')
        if new_status not in dict(PurchaseOrder.PURCHASE_STATUS):
            return Response({'detail': '无效的状态'}, status=status.HTTP_400_BAD_REQUEST)

        if new_status == 'ordered':
            items_data = request.data.get('items')
            if isinstance(items_data, list):
                item_ids = {it.get('id') for it in items_data if it.get('id')}
                items_qs = PurchaseItem.objects.filter(purchase_order=po, id__in=item_ids)
                for rec in items_data:
                    item_id = rec.get('id')
                    if not item_id:
                        continue
                    try:
                        item = items_qs.get(id=item_id)
                    except PurchaseItem.DoesNotExist:
                        continue
                    tn = (rec.get('tracking_number') or '').strip()
                    ec = (rec.get('express_company') or '').strip()
                    item.tracking_number = tn
                    item.express_company = ec
                    item.save()

        if new_status == 'received':
            items_data = request.data.get('items')
            if isinstance(items_data, list):
                item_ids = {it.get('id') for it in items_data if it.get('id')}
                items_qs = PurchaseItem.objects.filter(purchase_order=po, id__in=item_ids)
                for rec in items_data:
                    item_id = rec.get('id')
                    if item_id is None:
                        continue
                    qty = rec.get('received_qty')
                    if qty is not None:
                        try:
                            qty = int(qty)
                            if qty < 0:
                                qty = 0
                        except (TypeError, ValueError):
                            continue
                        try:
                            item = items_qs.get(id=item_id)
                            item.received_qty = qty
                            item.save()
                        except PurchaseItem.DoesNotExist:
                            continue
                all_full = all(
                    item.received_qty >= item.required_qty
                    for item in po.items.all()
                )
                if all_full:
                    po.status = 'received'
                else:
                    po.status = 'ordered'
                po.save()
                return Response(PurchaseOrderSerializer(po).data)

        po.status = new_status
        po.save()
        return Response(PurchaseOrderSerializer(po).data)

    @action(detail=False, methods=['get'], url_path='tracking-query')
    def tracking_query(self, request):
        """快递100 物流查询（试用 API）。GET ?tracking_number=xxx&express_company=SF"""
        from inventory.services.kuaidi100_service import query_tracking
        tracking_number = (request.query_params.get('tracking_number') or '').strip()
        express_company = (request.query_params.get('express_company') or '').strip()
        if not tracking_number:
            return Response({'result': False, 'message': '缺少单号'}, status=status.HTTP_400_BAD_REQUEST)
        out = query_tracking(tracking_number, express_company)
        if out.get('result'):
            return Response(out)
        return Response(out, status=status.HTTP_400_BAD_REQUEST)


class SpotSalesViewSet(viewsets.ViewSet):
    """现货销售：可用量（排除 N 天内订单锁定）、临期提示、礼盒可售推荐"""
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request):
        try:
            lock_days = request.query_params.get('lock_days', '10').strip()
            try:
                lock_days = max(1, min(365, int(lock_days)))
            except ValueError:
                lock_days = 10

            today = timezone.now().date()
            end_date = today + timedelta(days=lock_days)

            # 未来 N 天内订单锁定的数量（按商品汇总）
            locked_qty_map = defaultdict(int)
            locks = StockLock.objects.filter(
                status='locked',
                order__delivery_date__gte=today,
                order__delivery_date__lte=end_date,
            ).values('product_id').annotate(locked=Sum('locked_qty'))
            for row in locks:
                locked_qty_map[row['product_id']] = row['locked']

            def parse_shelf_days(notes):
                if not notes:
                    return None
                m = re.search(r'保质期[：:]\s*(\d+)', notes)
                if m:
                    return int(m.group(1))
                m = re.search(r'保质期\s*(\d+)\s*天', notes)
                if m:
                    return int(m.group(1))
                return None

            # 只显示有库存的商品（不显示库存为 0 的）
            products = Product.objects.filter(stock_quantity__gt=0).select_related('category')
            product_list = []
            for p in products:
                locked = locked_qty_map.get(p.id, 0)
                available_spot = max(0, p.stock_quantity - locked)
                shelf_days = parse_shelf_days(p.notes or '')
                expiry_hint = None
                suggest_priority = False
                if shelf_days is not None:
                    expiry_hint = f'保质期{shelf_days}天'
                    if shelf_days <= 90:
                        suggest_priority = True
                        expiry_hint = f'约3个月内到期（{shelf_days}天）'

                category_name = ''
                if p.category_id and p.category:
                    category_name = p.category.name

                product_list.append({
                    'id': p.id,
                    'product_code': p.product_code,
                    'name': p.name,
                    'category_name': category_name,
                    'stock_quantity': p.stock_quantity,
                    'locked_next_n_days': locked,
                    'available_spot': available_spot,
                    'expiry_hint': expiry_hint,
                    'suggest_priority': suggest_priority,
                })

            # 礼盒推荐：分类名为「盒子」的商品，按 BOM 算可售盒数
            box_category = Category.objects.filter(name__icontains='盒子').first()
            gift_boxes_raw = []
            if box_category:
                boxes = Product.objects.filter(category_id=box_category.id)
                for box in boxes:
                    comps = ProductComposition.objects.filter(box_product_id=box.id).select_related('component_product')
                    if not comps.exists():
                        gift_boxes_raw.append({
                            'id': box.id,
                            'name': box.name,
                            'product_code': (box.product_code or '').strip() or f'id_{box.id}',
                            'stock_quantity': box.stock_quantity,
                            'recommend_sellable': 0,
                            'reason': '未配置组成',
                            'components': [],
                        })
                        continue
                    # 按组件可用量计算最多可售盒数
                    available_map = {item['id']: item['available_spot'] for item in product_list}
                    max_by_component = None
                    components_detail = []
                    for c in comps:
                        comp_avail = available_map.get(c.component_product_id, 0)
                        per_box = max(1, c.quantity)
                        can_make = comp_avail // per_box
                        components_detail.append({
                            'component_name': c.component_product.name,
                            'required_per_box': c.quantity,
                            'available_spot': comp_avail,
                            'max_boxes_from_this': can_make,
                        })
                        if max_by_component is None or can_make < max_by_component:
                            max_by_component = can_make
                    recommend_sellable = min(box.stock_quantity, max_by_component or 0)
                    reason = '库存与组件均可满足' if recommend_sellable > 0 else '组件或礼盒库存不足'
                    gift_boxes_raw.append({
                        'id': box.id,
                        'name': box.name,
                        'product_code': (box.product_code or '').strip() or f'id_{box.id}',
                        'stock_quantity': box.stock_quantity,
                        'recommend_sellable': recommend_sellable,
                        'reason': reason,
                        'components': components_detail,
                    })

            # 按货号合并同名/同货号礼盒，避免重复行；优先展示有库存或可推荐的
            by_code = {}
            for row in gift_boxes_raw:
                code = row['product_code']
                if code not in by_code:
                    by_code[code] = {**row}
                else:
                    by_code[code]['stock_quantity'] = (by_code[code].get('stock_quantity') or 0) + (row.get('stock_quantity') or 0)
                    by_code[code]['recommend_sellable'] = max(by_code[code].get('recommend_sellable') or 0, row.get('recommend_sellable') or 0)
                    if (row.get('recommend_sellable') or 0) > 0 and (by_code[code].get('reason') or '').startswith('未配置'):
                        by_code[code]['reason'] = row.get('reason', '')
                        by_code[code]['components'] = row.get('components') or []
            gift_boxes = list(by_code.values())
            # 排序：可推荐销售 > 0 的在前，其次礼盒库存 > 0 的，其余在后
            gift_boxes.sort(key=lambda x: (
                0 if (x.get('recommend_sellable') or 0) > 0 else 1,
                0 if (x.get('stock_quantity') or 0) > 0 else 1,
                -(x.get('recommend_sellable') or 0),
                -(x.get('stock_quantity') or 0),
            ))

            return Response({
                'lock_days': lock_days,
                'date_range': {'start': today.isoformat(), 'end': end_date.isoformat()},
                'products': product_list,
                'gift_boxes': gift_boxes,
            })
        except Exception as e:
            return Response(
                {'detail': str(e), 'message': '现货销售数据加载失败'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
