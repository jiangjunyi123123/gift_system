<template>
  <div class="placeholder-page">
    <el-result
      icon="info"
      title="功能开发中"
      sub-title="个人资料功能正在紧张开发中，敬请期待！"
    >
      <template #extra>
        <el-button type="primary" @click="$router.push('/dashboard')">
          返回工作台
        </el-button>
      </template>
    </el-result>
  </div>
</template>

<script setup>
</script>

<style scoped>
.placeholder-page {
  padding: 40px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
</style>