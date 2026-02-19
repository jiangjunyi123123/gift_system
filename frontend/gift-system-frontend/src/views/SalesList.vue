<template>
  <div class="sales-list-modern">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-text">
          <h1 class="page-title">📋 销售订单</h1>
          <p class="page-subtitle">管理所有销售订单和客户信息</p>
        </div>
        <div class="header-actions">
          <el-button
            type="primary"
            :icon="Plus"
            @click="handleCreateOrder"
            class="action-btn"
          >
            新建销售
          </el-button>
          <el-button
            :icon="Refresh"
            @click="handleRefresh"
            :loading="refreshing"
            class="action-btn"
          >
            刷新
          </el-button>
          <el-button
            :icon="Download"
            @click="handleExportOrders"
            class="action-btn"
          >
            导出
          </el-button>
          <el-button
            :icon="Operation"
            @click="toggleBatchActions"
            :type="showBatchActions ? 'primary' : ''"
            class="action-btn"
          >
            批量操作
          </el-button>
        </div>
      </div>
    </div>

    <!-- 批量操作面板 -->
    <el-card v-if="showBatchActions" class="batch-actions-card" shadow="hover">
      <div class="batch-header">
        <span class="batch-title">批量操作</span>
        <span class="batch-count">已选择 {{ selectedOrders.length }} 个订单</span>
      </div>
      <div class="batch-actions">
        <el-button-group>
          <el-button @click="handleBatchUpdateStatus('confirmed')" :disabled="selectedOrders.length === 0">
            <el-icon><Check /></el-icon>
            批量确认
          </el-button>
          <el-button @click="handleBatchUpdateStatus('paid')" :disabled="selectedOrders.length === 0">
            <el-icon><Money /></el-icon>
            批量标记已支付
          </el-button>
          <el-button @click="handleBatchUpdateStatus('delivered')" :disabled="selectedOrders.length === 0">
            <el-icon><Box /></el-icon>
            批量标记已发货
          </el-button>
          <el-button @click="handleBatchUpdateStatus('completed')" :disabled="selectedOrders.length === 0">
            <el-icon><CircleCheck /></el-icon>
            批量完成
          </el-button>
          <el-button @click="handleBatchDelete" type="danger" :disabled="selectedOrders.length === 0">
            <el-icon><Delete /></el-icon>
            批量删除
          </el-button>
        </el-button-group>
        <el-button @click="clearSelection" link>取消选择</el-button>
      </div>
    </el-card>

    <!-- 筛选卡片 -->
    <el-card class="filter-card" shadow="hover">
      <el-form :model="filterForm" label-width="80px">
        <el-row :gutter="20">
          <el-col :xs="24" :sm="8" :md="6">
            <el-form-item label="订单状态">
              <el-select
                v-model="filterForm.status"
                placeholder="全部状态"
                clearable
                class="full-width"
                @change="handleFilterChange"
              >
                <el-option label="全部" value=""></el-option>
                <el-option label="草稿" value="draft"></el-option>
                <el-option label="已确认" value="confirmed"></el-option>
                <el-option label="已支付" value="paid"></el-option>
                <el-option label="已发货" value="delivered"></el-option>
                <el-option label="已完成" value="completed"></el-option>
                <el-option label="已取消" value="cancelled"></el-option>
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="8" :md="6">
            <el-form-item label="客户姓名">
              <el-input
                v-model="filterForm.customer_name"
                placeholder="输入客户姓名"
                clearable
                @clear="handleFilterChange"
                @keyup.enter="handleSearch"
              ></el-input>
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="8" :md="6">
            <el-form-item label="订单号">
              <el-input
                v-model="filterForm.order_number"
                placeholder="输入订单号"
                clearable
                @clear="handleFilterChange"
                @keyup.enter="handleSearch"
              ></el-input>
            </el-form-item>
          </el-col>
          <el-col :xs="24" :sm="8" :md="6">
            <el-form-item label="日期范围">
              <el-date-picker
                v-model="filterForm.date_range"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                class="full-width"
                value-format="YYYY-MM-DD"
                @change="handleFilterChange"
              ></el-date-picker>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24" style="text-align: right;">
            <el-button @click="handleResetFilter">重置</el-button>
            <el-button type="primary" @click="handleSearch" :loading="loading">
              查询
            </el-button>
          </el-col>
        </el-row>
      </el-form>
    </el-card>

    <!-- 统计卡片 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :xs="12" :sm="6">
        <div class="stat-card total" @click="handleStatClick('')">
          <div class="stat-icon">📦</div>
          <div class="stat-content">
            <div class="stat-value">{{ stats.total_orders || 0 }}</div>
            <div class="stat-label">总订单数</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-card today" @click="handleStatClick('draft')">
          <div class="stat-icon">📝</div>
          <div class="stat-content">
            <div class="stat-value">{{ stats.draft_orders || 0 }}</div>
            <div class="stat-label">草稿订单</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-card revenue" @click="handleStatClick('paid')">
          <div class="stat-icon">💰</div>
          <div class="stat-content">
            <div class="stat-value">¥{{ formatAmount(stats.today_revenue) || '0.00' }}</div>
            <div class="stat-label">今日营收</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="6">
        <div class="stat-card pending" @click="handleStatClick('confirmed')">
          <div class="stat-icon">⏳</div>
          <div class="stat-content">
            <div class="stat-value">{{ stats.pending_orders || 0 }}</div>
            <div class="stat-label">待处理</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 订单列表 -->
    <el-card class="list-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <span class="card-title">订单列表</span>
            <span class="card-subtitle">共 {{ pagination.total }} 条记录</span>
          </div>
          <div class="header-actions">
            <el-button-group>
              <el-button
                :type="viewMode === 'table' ? 'primary' : ''"
                @click="handleViewModeChange('table')"
              >
                <el-icon><Grid /></el-icon>
                表格
              </el-button>
              <el-button
                :type="viewMode === 'card' ? 'primary' : ''"
                @click="handleViewModeChange('card')"
              >
                <el-icon><Menu /></el-icon>
                卡片
              </el-button>
            </el-button-group>
          </div>
        </div>
      </template>

      <!-- 调试信息 -->
      <div v-if="debugMode" class="debug-info">
        <p>订单数量: {{ orderList.length }}</p>
        <p>选中的订单: {{ selectedOrders.length }}</p>
        <p>当前页码: {{ pagination.currentPage }}</p>
        <p>筛选状态: {{ filterForm.status }}</p>
      </div>

      <!-- 表格视图 -->
      <div v-if="viewMode === 'table'">
        <el-table
          :data="orderList"
          v-loading="loading"
          style="width: 100%"
          @sort-change="handleSortChange"
          @selection-change="handleSelectionChange"
          :row-class-name="getRowClassName"
        >
          <el-table-column type="selection" width="55" v-if="showBatchActions"></el-table-column>

          <el-table-column type="expand">
            <template #default="{ row }">
              <div class="order-expand">
                <div class="expand-header">
                  <h4>订单详情</h4>
                  <div class="order-meta">
                    <span>创建时间: {{ formatDateTime(row.created_at) }}</span>
                    <span v-if="row.updated_at">更新时间: {{ formatDateTime(row.updated_at) }}</span>
                    <span>创建人: {{ row.created_by_name || '系统' }}</span>
                  </div>
                </div>

                <h4>订单商品</h4>
                <el-table :data="row.items || []" size="small" border>
                  <el-table-column label="商品图片" width="80">
                    <template #default="{ row: item }">
                      <el-image
                        :src="item.product_image || item.product_info?.image_url || '/default-product.png'"
                        :alt="item.product_name || item.product_info?.name"
                        fit="cover"
                        class="product-thumb"
                      ></el-image>
                    </template>
                  </el-table-column>
                  <el-table-column label="商品信息" min-width="200">
                    <template #default="{ row: item }">
                      <div class="product-info">
                        <div class="product-name">{{ item.product_name || item.product_info?.name || '未知商品' }}</div>
                        <div class="product-code">编码: {{ item.product_code || item.product_info?.product_code || 'N/A' }}</div>
                        <div v-if="item.specification || item.specification_display" class="product-spec">
                          规格: {{ item.specification || item.specification_display }}
                        </div>
                      </div>
                    </template>
                  </el-table-column>
                  <el-table-column label="单价" width="100" align="right">
                    <template #default="{ row: item }">
                      ¥{{ formatAmount(item.unit_price) }}
                    </template>
                  </el-table-column>
                  <el-table-column label="数量" width="80" align="center">
                    <template #default="{ row: item }">
                      {{ item.quantity || 0 }}
                    </template>
                  </el-table-column>
                  <el-table-column label="小计" width="120" align="right">
                    <template #default="{ row: item }">
                      <span class="subtotal">¥{{ formatAmount(item.subtotal) }}</span>
                    </template>
                  </el-table-column>
                </el-table>

                <div class="order-summary-expand">
                  <el-row :gutter="20">
                    <el-col :span="12">
                      <div class="summary-item">
                        <span class="label">商品总额:</span>
                        <span class="value">¥{{ formatAmount(row.total_amount) }}</span>
                      </div>
                      <div class="summary-item" v-if="row.discount_amount > 0">
                        <span class="label">优惠金额:</span>
                        <span class="value discount">-¥{{ formatAmount(row.discount_amount) }}</span>
                      </div>
                      <div class="summary-item" v-if="row.shipping_fee > 0">
                        <span class="label">运费:</span>
                        <span class="value">+¥{{ formatAmount(row.shipping_fee) }}</span>
                      </div>
                      <div class="summary-item final-amount">
                        <span class="label">实付金额:</span>
                        <span class="value">¥{{ formatAmount(row.final_amount || row.total_amount) }}</span>
                      </div>
                    </el-col>
                    <el-col :span="12">
                      <div class="order-notes" v-if="row.notes">
                        <h4>订单备注</h4>
                        <p>{{ row.notes }}</p>
                      </div>
                      <div class="shipping-info" v-if="row.shipping_address">
                        <h4>配送信息</h4>
                        <p>{{ row.shipping_address }}</p>
                      </div>
                    </el-col>
                  </el-row>
                </div>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="订单号" width="180" sortable="custom" prop="order_number">
            <template #default="{ row }">
              <div class="order-number">
                <span class="number-text">{{ row.order_number || 'N/A' }}</span>
                <el-tag
                  v-if="row.status === 'draft'"
                  type="info"
                  size="small"
                >
                  草稿
                </el-tag>
                <el-tag
                  v-else-if="row.status === 'paid'"
                  type="warning"
                  size="small"
                >
                  已支付
                </el-tag>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="客户信息" min-width="200">
            <template #default="{ row }">
              <div class="customer-info">
                <div class="customer-name">
                  <el-icon><User /></el-icon>
                  {{ row.customer_info?.nickname || '未知客户' }}
                </div>
                <div class="customer-phone" v-if="row.customer_info?.phone">
                  <el-icon><Phone /></el-icon>
                  {{ row.customer_info.phone }}
                </div>
                <div class="customer-type">
                  <el-tag size="small" :type="getCustomerTypeTag(row.customer_info?.customer_type)">
                    {{ getCustomerTypeText(row.customer_info?.customer_type) }}
                  </el-tag>
                </div>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="订单状态" width="120">
            <template #default="{ row }">
              <el-tag :type="getStatusTagType(row.status)" effect="light">
                {{ getStatusText(row.status) }}
              </el-tag>
            </template>
          </el-table-column>

          <el-table-column label="商品数量" width="100" align="center">
            <template #default="{ row }">
              {{ row.total_quantity || (row.items || []).length }} 件
            </template>
          </el-table-column>

          <el-table-column label="订单金额" width="120" align="right" sortable="custom" prop="total_amount">
            <template #default="{ row }">
              <span class="order-amount">¥{{ formatAmount(row.total_amount) }}</span>
            </template>
          </el-table-column>

          <el-table-column label="创建时间" width="180" sortable="custom" prop="created_at">
            <template #default="{ row }">
              <div class="create-time">
                {{ formatDateTime(row.created_at) }}
              </div>
            </template>
          </el-table-column>

          <el-table-column label="操作" width="250" fixed="right">
            <template #default="{ row }">
              <el-button
                type="primary"
                link
                @click="handleViewOrder(row)"
                :icon="View"
              >
                查看
              </el-button>

              <el-button
                type="success"
                link
                @click="handleEditOrder(row)"
                :icon="Edit"
                v-if="row.status === 'draft'"
              >
                编辑
              </el-button>

              <el-dropdown v-if="row.status !== 'draft'" @command="(command) => handleStatusCommand(row, command)">
                <el-button type="warning" link>
                  <el-icon><Operation /></el-icon>
                  状态
                  <el-icon class="el-icon--right"><arrow-down /></el-icon>
                </el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item
                      v-for="action in getAvailableActions(row.status)"
                      :key="action.command"
                      :command="action.command"
                    >
                      <el-icon v-if="action.icon"><component :is="action.icon" /></el-icon>
                      {{ action.text }}
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>

              <el-button
                type="danger"
                link
                @click="handleDeleteOrder(row)"
                :icon="Delete"
                v-if="row.status === 'draft' || row.status === 'cancelled'"
              >
                删除
              </el-button>

              <el-button
                type="info"
                link
                @click="handleCancelOrder(row)"
                :icon="Close"
                v-if="row.status !== 'cancelled' && row.status !== 'completed'"
              >
                取消
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 卡片视图 -->
      <div v-else class="card-view">
        <el-row :gutter="16">
          <el-col
            v-for="order in orderList"
            :key="order.id"
            :xs="24"
            :sm="12"
            :lg="8"
            class="order-card-col"
          >
            <el-card class="order-card" shadow="hover" :class="`status-${order.status}`">
              <template #header>
                <div class="order-card-header">
                  <div class="order-number">
                    <span class="number">{{ order.order_number || 'N/A' }}</span>
                    <el-tag
                      :type="getStatusTagType(order.status)"
                      size="small"
                    >
                      {{ getStatusText(order.status) }}
                    </el-tag>
                  </div>
                  <div class="order-time">
                    {{ formatDateTime(order.created_at) }}
                  </div>
                </div>
              </template>

              <div class="order-card-content">
                <div class="customer-section">
                  <div class="customer-name">
                    <el-icon><User /></el-icon>
                    {{ order.customer_info?.nickname || '未知客户' }}
                  </div>
                  <div class="customer-phone" v-if="order.customer_info?.phone">
                    <el-icon><Phone /></el-icon>
                    {{ order.customer_info.phone }}
                  </div>
                  <div class="customer-type">
                    <el-tag size="small" :type="getCustomerTypeTag(order.customer_info?.customer_type)">
                      {{ getCustomerTypeText(order.customer_info?.customer_type) }}
                    </el-tag>
                  </div>
                </div>

                <div class="products-section">
                  <div class="section-title">商品清单</div>
                  <div
                    v-for="item in (order.items || []).slice(0, 3)"
                    :key="item.id"
                    class="product-item"
                  >
                    <el-image
                      :src="item.product_image || item.product_info?.image_url || '/default-product.png'"
                      class="product-thumb"
                    ></el-image>
                    <div class="product-details">
                      <div class="product-name">{{ item.product_name || item.product_info?.name || '未知商品' }}</div>
                      <div class="product-meta">
                        <span class="quantity">×{{ item.quantity || 0 }}</span>
                        <span class="price">¥{{ formatAmount(item.unit_price) }}</span>
                      </div>
                    </div>
                  </div>
                  <div v-if="(order.items || []).length > 3" class="more-products">
                    还有 {{ (order.items || []).length - 3 }} 件商品...
                  </div>
                </div>

                <div class="order-summary">
                  <div class="total-amount">
                    <span class="label">订单总额:</span>
                    <span class="value">¥{{ formatAmount(order.total_amount) }}</span>
                  </div>
                  <div class="order-notes" v-if="order.notes">
                    <span class="label">备注:</span>
                    <span class="notes-text">{{ order.notes }}</span>
                  </div>
                </div>
              </div>

              <template #footer>
                <div class="order-card-actions">
                  <el-button
                    type="primary"
                    link
                    @click="handleViewOrder(order)"
                  >
                    查看详情
                  </el-button>
                  <el-button
                    type="success"
                    link
                    @click="handleEditOrder(order)"
                    v-if="order.status === 'draft'"
                  >
                    编辑
                  </el-button>

                  <el-dropdown v-if="order.status !== 'draft'" @command="(command) => handleStatusCommand(order, command)">
                    <el-button type="warning" link>
                      状态操作
                      <el-icon class="el-icon--right"><arrow-down /></el-icon>
                    </el-button>
                    <template #dropdown>
                      <el-dropdown-menu>
                        <el-dropdown-item
                          v-for="action in getAvailableActions(order.status)"
                          :key="action.command"
                          :command="action.command"
                        >
                          <el-icon v-if="action.icon"><component :is="action.icon" /></el-icon>
                          {{ action.text }}
                        </el-dropdown-item>
                      </el-dropdown-menu>
                    </template>
                  </el-dropdown>

                  <el-button
                    type="danger"
                    link
                    @click="handleDeleteOrder(order)"
                    v-if="order.status === 'draft' || order.status === 'cancelled'"
                  >
                    删除
                  </el-button>
                </div>
              </template>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <!-- 空状态 -->
      <div v-if="!loading && orderList.length === 0" class="empty-state">
        <el-empty description="暂无订单数据">
          <el-button type="primary" @click="handleCreateOrder">
            创建第一个订单
          </el-button>
        </el-empty>
      </div>

      <!-- 分页 -->
      <div class="pagination-container" v-if="orderList.length > 0">
        <el-pagination
          v-model:current-page="pagination.currentPage"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handlePageSizeChange"
          @current-change="handlePageChange"
        ></el-pagination>
      </div>
    </el-card>

    <!-- 订单详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="订单详情"
      width="90%"
      top="5vh"
      destroy-on-close
    >
      <div v-if="currentOrder" class="order-detail-content">
        <el-descriptions title="订单基本信息" :column="2" border>
          <el-descriptions-item label="订单号">{{ currentOrder.order_number }}</el-descriptions-item>
          <el-descriptions-item label="订单状态">
            <el-tag :type="getStatusTagType(currentOrder.status)">
              {{ getStatusText(currentOrder.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="客户姓名">{{ currentOrder.customer_info?.nickname || '未知客户' }}</el-descriptions-item>
          <el-descriptions-item label="客户电话">{{ currentOrder.customer_info?.phone || '无' }}</el-descriptions-item>
          <el-descriptions-item label="客户类型">
            <el-tag :type="getCustomerTypeTag(currentOrder.customer_info?.customer_type)">
              {{ getCustomerTypeText(currentOrder.customer_info?.customer_type) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="订单金额">¥{{ formatAmount(currentOrder.total_amount) }}</el-descriptions-item>
          <el-descriptions-item label="商品数量">{{ currentOrder.total_quantity || (currentOrder.items || []).length }} 件</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDateTime(currentOrder.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="创建人">{{ currentOrder.created_by_name || '系统' }}</el-descriptions-item>
          <el-descriptions-item label="更新时间" v-if="currentOrder.updated_at">
            {{ formatDateTime(currentOrder.updated_at) }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider></el-divider>

        <h3>商品清单</h3>
        <el-table :data="currentOrder.items || []" border style="width: 100%">
          <el-table-column label="商品图片" width="80">
            <template #default="{ row }">
              <el-image
                :src="row.product_image || row.product_info?.image_url || '/default-product.png'"
                :alt="row.product_name || row.product_info?.name"
                fit="cover"
                class="product-thumb"
              ></el-image>
            </template>
          </el-table-column>
          <el-table-column label="商品信息" min-width="200">
            <template #default="{ row }">
              <div class="product-info">
                <div class="product-name">{{ row.product_name || row.product_info?.name || '未知商品' }}</div>
                <div class="product-code">编码: {{ row.product_code || row.product_info?.product_code || 'N/A' }}</div>
                <div v-if="row.specification || row.specification_display" class="product-spec">
                  规格: {{ row.specification || row.specification_display }}
                </div>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="单价" width="100" align="right">
            <template #default="{ row }">
              ¥{{ formatAmount(row.unit_price) }}
            </template>
          </el-table-column>
          <el-table-column label="数量" width="80" align="center">
            <template #default="{ row }">
              {{ row.quantity || 0 }}
            </template>
          </el-table-column>
          <el-table-column label="小计" width="120" align="right">
            <template #default="{ row }">
              <span class="subtotal">¥{{ formatAmount(row.subtotal) }}</span>
            </template>
          </el-table-column>
        </el-table>

        <el-divider></el-divider>

        <div class="order-summary-detail">
          <h3>订单汇总</h3>
          <div class="summary-row">
            <span class="label">商品总额:</span>
            <span class="value">¥{{ formatAmount(currentOrder.total_amount) }}</span>
          </div>
          <div class="summary-row" v-if="currentOrder.discount_amount > 0">
            <span class="label">优惠金额:</span>
            <span class="value discount">-¥{{ formatAmount(currentOrder.discount_amount) }}</span>
          </div>
          <div class="summary-row" v-if="currentOrder.shipping_fee > 0">
            <span class="label">运费:</span>
            <span class="value">+¥{{ formatAmount(currentOrder.shipping_fee) }}</span>
          </div>
          <div class="summary-row final-amount">
            <span class="label">实付金额:</span>
            <span class="value">¥{{ formatAmount(currentOrder.final_amount || currentOrder.total_amount) }}</span>
          </div>
        </div>

        <el-divider></el-divider>

        <div class="order-notes-detail" v-if="currentOrder.notes">
          <h3>订单备注</h3>
          <p>{{ currentOrder.notes }}</p>
        </div>

        <div class="shipping-info-detail" v-if="currentOrder.shipping_address">
          <h3>配送信息</h3>
          <p>{{ currentOrder.shipping_address }}</p>
        </div>
      </div>
      <div v-else>
        <p>加载中...</p>
      </div>

      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="handleEditOrder(currentOrder)" v-if="currentOrder?.status === 'draft'">
          编辑订单
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus,
  Refresh,
  Download,
  View,
  Edit,
  Delete,
  Check,
  Close,
  Grid,
  Menu,
  User,
  Phone,
  Operation,
  Money,
  Box,
  CircleCheck,
  ArrowDown
} from '@element-plus/icons-vue'

// 导入 API
import {
  getOrders,
  getTodayStats,
  updateOrder,
  deleteOrder as apiDeleteOrder,
  exportOrders,
  batchUpdateOrders
} from '@/api/sales.js'

const router = useRouter()

// 响应式数据
const loading = ref(false)
const refreshing = ref(false)
const viewMode = ref('table')
const orderList = ref([])
const selectedOrders = ref([])
const showBatchActions = ref(false)
const detailDialogVisible = ref(false)
const currentOrder = ref(null)
const debugMode = ref(true) // 设置为 true 来显示调试信息

// 筛选表单
const filterForm = reactive({
  status: '',
  customer_name: '',
  order_number: '',
  date_range: []
})

// 分页数据
const pagination = reactive({
  currentPage: 1,
  pageSize: 20,
  total: 0
})

// 统计数据
const stats = reactive({
  total_orders: 0,
  today_orders: 0,
  today_revenue: 0,
  pending_orders: 0,
  draft_orders: 0
})

// 调试方法 - 添加控制台日志
const logAction = (action, data = null) => {
  console.log(`🔧 ${action}`, data)
}

// 方法 - 核心功能
const loadOrders = async () => {
  try {
    loading.value = true
    logAction('开始加载订单')

    const params = {
      page: pagination.currentPage,
      page_size: pagination.pageSize
    }

    // 添加筛选条件
    if (filterForm.status) {
      params.status = filterForm.status
    }
    if (filterForm.customer_name) {
      params.customer_name = filterForm.customer_name
    }
    if (filterForm.order_number) {
      params.order_number = filterForm.order_number
    }
    if (filterForm.date_range && filterForm.date_range.length === 2) {
      params.start_date = filterForm.date_range[0]
      params.end_date = filterForm.date_range[1]
    }

    logAction('请求参数', params)
    const response = await getOrders(params)
    logAction('API响应', response)

    if (response && response.status === 200) {
      const responseData = response.data
      logAction('响应数据', responseData)

      if (responseData && responseData.results && Array.isArray(responseData.results)) {
        orderList.value = responseData.results
        pagination.total = responseData.count || 0
        logAction('订单加载成功', { count: orderList.value.length })
        ElMessage.success(`成功加载 ${orderList.value.length} 条订单`)
      } else {
        orderList.value = []
        pagination.total = 0
        ElMessage.warning('数据格式异常')
      }
    } else {
      orderList.value = []
      pagination.total = 0
      ElMessage.error('获取订单列表失败')
    }

  } catch (error) {
    console.error('加载订单失败:', error)
    ElMessage.error('加载订单失败，请检查网络连接')
    orderList.value = []
    pagination.total = 0
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

const loadStats = async () => {
  try {
    logAction('加载统计数据')
    const response = await getTodayStats()
    logAction('统计响应', response)

    if (response && response.status === 200) {
      const data = response.data || {}
      Object.assign(stats, {
        total_orders: data.total_orders || 0,
        today_orders: data.today_orders || 0,
        today_revenue: data.today_revenue || 0,
        pending_orders: data.pending_orders || 0,
        draft_orders: data.draft_orders || 0
      })
      logAction('统计数据更新', stats)
    }
  } catch (error) {
    console.error('加载统计失败:', error)
  }
}

// 事件处理函数
const handleCreateOrder = () => {
  logAction('创建订单')
  router.push('/sales/create')
}

const handleRefresh = () => {
  logAction('刷新数据')
  refreshing.value = true
  pagination.currentPage = 1
  loadOrders()
  loadStats()
}

const handleSearch = () => {
  logAction('执行搜索', filterForm)
  pagination.currentPage = 1
  loadOrders()
}

const handleResetFilter = () => {
  logAction('重置筛选')
  Object.assign(filterForm, {
    status: '',
    customer_name: '',
    order_number: '',
    date_range: []
  })
  pagination.currentPage = 1
  loadOrders()
}

const handleFilterChange = () => {
  logAction('筛选条件变化', filterForm)
  pagination.currentPage = 1
  loadOrders()
}

const handleStatClick = (status) => {
  logAction('统计卡片点击', status)
  filterForm.status = status
  pagination.currentPage = 1
  loadOrders()
}

const handleViewModeChange = (mode) => {
  logAction('切换视图模式', mode)
  viewMode.value = mode
}

const toggleBatchActions = () => {
  logAction('切换批量操作面板')
  showBatchActions.value = !showBatchActions.value
  if (!showBatchActions.value) {
    clearSelection()
  }
}

// 批量操作功能
const handleSelectionChange = (selection) => {
  logAction('选择变化', selection)
  selectedOrders.value = selection
}

const clearSelection = () => {
  logAction('清空选择')
  selectedOrders.value = []
}

const handleBatchUpdateStatus = async (newStatus) => {
  if (selectedOrders.value.length === 0) {
    ElMessage.warning('请先选择订单')
    return
  }

  logAction('批量更新状态', { count: selectedOrders.value.length, status: newStatus })

  try {
    await ElMessageBox.confirm(
      `确定要将选中的 ${selectedOrders.value.length} 个订单状态更新为 "${getStatusText(newStatus)}" 吗？`,
      '确认批量更新',
      {
        type: 'warning',
        confirmButtonText: '确定更新',
        cancelButtonText: '取消'
      }
    )

    loading.value = true
    const orderIds = selectedOrders.value.map(order => order.id)
    const response = await batchUpdateOrders({
      order_ids: orderIds,
      status: newStatus
    })

    if (response && response.status === 200) {
      ElMessage.success(`成功更新 ${orderIds.length} 个订单状态`)
      clearSelection()
      loadOrders()
    } else {
      ElMessage.error('批量更新失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('批量更新失败:', error)
      ElMessage.error('批量更新失败')
    }
  } finally {
    loading.value = false
  }
}

const handleBatchDelete = async () => {
  if (selectedOrders.value.length === 0) {
    ElMessage.warning('请先选择订单')
    return
  }

  logAction('批量删除', { count: selectedOrders.value.length })

  try {
    await ElMessageBox.confirm(
      `确定要删除选中的 ${selectedOrders.value.length} 个订单吗？此操作不可恢复。`,
      '确认批量删除',
      {
        type: 'warning',
        confirmButtonText: '确定删除',
        cancelButtonText: '取消'
      }
    )

    loading.value = true
    // 这里可以调用批量删除API，或者循环删除单个订单
    for (const order of selectedOrders.value) {
      await apiDeleteOrder(order.id)
    }

    ElMessage.success(`成功删除 ${selectedOrders.value.length} 个订单`)
    clearSelection()
    loadOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('批量删除失败:', error)
      ElMessage.error('批量删除失败')
    }
  } finally {
    loading.value = false
  }
}

// 单个订单操作
const handleViewOrder = (order) => {
  logAction('查看订单', order)
  currentOrder.value = order
  detailDialogVisible.value = true
}

const handleEditOrder = (order) => {
  logAction('编辑订单', order)
  if (order && order.id) {
    router.push(`/sales/create?order_id=${order.id}`)
  } else {
    ElMessage.error('无法编辑订单：订单ID不存在')
  }
}

const handleDeleteOrder = async (order) => {
  logAction('删除订单', order)

  try {
    await ElMessageBox.confirm(
      `确定要删除订单 ${order.order_number} 吗？此操作不可恢复。`,
      '确认删除',
      {
        type: 'warning',
        confirmButtonText: '确定删除',
        cancelButtonText: '取消'
      }
    )

    loading.value = true
    const response = await apiDeleteOrder(order.id)

    if (response && response.status === 200) {
      ElMessage.success('订单删除成功')
      loadOrders()
    } else {
      ElMessage.error('删除订单失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除订单失败:', error)
      ElMessage.error('删除订单失败')
    }
  } finally {
    loading.value = false
  }
}

const handleCancelOrder = async (order) => {
  logAction('取消订单', order)

  try {
    await ElMessageBox.confirm(
      `确定要取消订单 ${order.order_number} 吗？`,
      '确认取消订单',
      {
        type: 'warning',
        confirmButtonText: '确定取消',
        cancelButtonText: '取消'
      }
    )

    loading.value = true
    const response = await updateOrder(order.id, { status: 'cancelled' })

    if (response && response.status === 200) {
      ElMessage.success('订单取消成功')
      loadOrders()
    } else {
      ElMessage.error('取消订单失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消订单失败:', error)
      ElMessage.error('取消订单失败')
    }
  } finally {
    loading.value = false
  }
}

// 订单状态管理
const handleStatusCommand = async (order, command) => {
  logAction('状态命令', { order: order.order_number, command })

  try {
    await ElMessageBox.confirm(
      `确定要将订单 ${order.order_number} 的状态更新为 "${getStatusText(command)}" 吗？`,
      '确认更新状态',
      {
        type: 'warning',
        confirmButtonText: '确定更新',
        cancelButtonText: '取消'
      }
    )

    loading.value = true
    const response = await updateOrder(order.id, { status: command })

    if (response && response.status === 200) {
      ElMessage.success('订单状态更新成功')
      loadOrders()
    } else {
      ElMessage.error('更新订单状态失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('更新订单状态失败:', error)
      ElMessage.error('更新订单状态失败')
    }
  } finally {
    loading.value = false
  }
}

// 分页处理
const handlePageSizeChange = (size) => {
  logAction('分页大小变化', size)
  pagination.pageSize = size
  pagination.currentPage = 1
  loadOrders()
}

const handlePageChange = (page) => {
  logAction('页码变化', page)
  pagination.currentPage = page
  loadOrders()
}

const handleSortChange = ({ prop, order }) => {
  logAction('排序变化', { prop, order })
}

// 其他方法保持不变...
const handleExportOrders = async () => {
  try {
    loading.value = true

    const params = {}
    if (filterForm.status) params.status = filterForm.status
    if (filterForm.customer_name) params.customer_name = filterForm.customer_name
    if (filterForm.order_number) params.order_number = filterForm.order_number
    if (filterForm.date_range && filterForm.date_range.length === 2) {
      params.start_date = filterForm.date_range[0]
      params.end_date = filterForm.date_range[1]
    }

    const response = await exportOrders(params)

    if (response && response.status === 200) {
      const blob = new Blob([response.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `销售订单_${new Date().toISOString().split('T')[0]}.xlsx`
      link.click()
      window.URL.revokeObjectURL(url)

      ElMessage.success('导出成功')
    } else {
      ElMessage.error('导出失败')
    }
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  } finally {
    loading.value = false
  }
}

// 工具方法
const getStatusText = (status) => {
  const statusMap = {
    draft: '草稿',
    confirmed: '已确认',
    paid: '已支付',
    delivered: '已发货',
    completed: '已完成',
    cancelled: '已取消'
  }
  return statusMap[status] || status
}

const getStatusTagType = (status) => {
  const typeMap = {
    draft: 'info',
    confirmed: 'primary',
    paid: 'warning',
    delivered: 'success',
    completed: 'success',
    cancelled: 'danger'
  }
  return typeMap[status] || 'info'
}

const getCustomerTypeText = (type) => {
  const typeMap = {
    retail: '散客',
    vip: 'VIP客户',
    enterprise: '企业客户'
  }
  return typeMap[type] || type
}

const getCustomerTypeTag = (type) => {
  const typeMap = {
    retail: '',
    vip: 'warning',
    enterprise: 'success'
  }
  return typeMap[type] || ''
}

const formatDateTime = (dateString) => {
  if (!dateString) return ''
  try {
    const date = new Date(dateString)
    return date.toLocaleString('zh-CN')
  } catch {
    return dateString
  }
}

const formatAmount = (amount) => {
  if (!amount) return '0.00'
  return parseFloat(amount).toFixed(2)
}

const getAvailableActions = (currentStatus) => {
  const actions = {
    confirmed: [
      { command: 'paid', text: '标记为已支付', icon: Money },
      { command: 'cancelled', text: '取消订单', icon: Close }
    ],
    paid: [
      { command: 'delivered', text: '标记为已发货', icon: Box },
      { command: 'cancelled', text: '取消订单', icon: Close }
    ],
    delivered: [
      { command: 'completed', text: '标记为已完成', icon: CircleCheck },
      { command: 'cancelled', text: '取消订单', icon: Close }
    ],
    completed: [
      { command: 'cancelled', text: '取消订单', icon: Close }
    ],
    cancelled: []
  }
  return actions[currentStatus] || []
}

const getRowClassName = ({ row }) => {
  return `status-row-${row.status}`
}

// 生命周期
onMounted(() => {
  logAction('组件挂载')
  loadOrders()
  loadStats()
})
</script>

<style scoped>
/* 样式保持不变... */
</style>
