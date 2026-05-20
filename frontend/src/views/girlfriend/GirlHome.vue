<template>
  <div class="page-container">
    <div class="page-header">
      <h1 class="page-title">情绪树洞</h1>
      <van-button size="small" plain @click="logout">退出</van-button>
    </div>

    <div class="welcome-card card">
      <h2>Hi, {{ authStore.user?.nickname }}</h2>
      <p>这里是你的安全空间，有什么想说的都可以告诉我。</p>
    </div>

    <div class="placeholder">
      <p>女生端功能开发中...</p>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

function logout() {
  authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.welcome-card {
  text-align: center;
  padding: 24px;
}

.welcome-card h2 {
  font-size: 20px;
  margin-bottom: 8px;
}

.welcome-card p {
  color: #666;
}

.placeholder {
  text-align: center;
  padding: 40px;
  color: #999;
}
</style>
