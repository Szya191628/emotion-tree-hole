<template>
  <div class="page-container">
    <!-- 页面头部 -->
    <div class="page-header">
      <h1 class="page-title">她的情绪</h1>
      <van-button size="small" plain @click="logout">退出</van-button>
    </div>

    <!-- 欢迎卡片 -->
    <div class="welcome-card card">
      <div class="welcome-text">
        <h2>Hi, {{ authStore.user?.nickname }}</h2>
        <p>当她愿意分享情绪时，你会在这里看到</p>
      </div>
    </div>

    <!-- 加载状态 -->
    <van-loading v-if="loading" class="loading" size="36px" vertical>
      加载中...
    </van-loading>

    <!-- 空状态 -->
    <van-empty
      v-else-if="cards.length === 0"
      description="暂时没有收到她的分享"
      image="search"
    />

    <!-- 卡片列表 -->
    <div v-else class="card-list">
      <div
        v-for="card in cards"
        :key="card.id"
        class="emotion-card card"
        @click="goToDetail(card.id)"
      >
        <!-- 卡片头部 -->
        <div class="card-header">
          <div class="emotion-tags">
            <span
              v-for="tag in card.emotion_labels?.slice(0, 3)"
              :key="tag"
              class="emotion-tag primary"
            >
              {{ tag }}
            </span>
          </div>
          <div class="risk-badge" :class="getRiskClass(card.risk_level)">
            {{ getRiskText(card.risk_level) }}
          </div>
        </div>

        <!-- 卡片内容 -->
        <div class="card-content">
          <p class="summary text-ellipsis-2">{{ card.summary || '暂无摘要' }}</p>
        </div>

        <!-- 卡片底部 -->
        <div class="card-footer">
          <span class="time">{{ formatTime(card.created_at) }}</span>
          <van-icon name="arrow" color="#999" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { getSharedCards } from '../../api/partner'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(false)
const cards = ref([])

onMounted(() => {
  loadCards()
})

async function loadCards() {
  loading.value = true
  try {
    const data = await getSharedCards()
    cards.value = data.cards || []
  } catch (error) {
    console.error('获取卡片列表失败:', error)
  } finally {
    loading.value = false
  }
}

function goToDetail(sessionId) {
  router.push(`/partner/sessions/${sessionId}`)
}

function getRiskClass(riskLevel) {
  const map = {
    low: 'risk-low',
    medium: 'risk-medium',
    high: 'risk-high'
  }
  return map[riskLevel] || 'risk-low'
}

function getRiskText(riskLevel) {
  const map = {
    low: '平静',
    medium: '波动',
    high: '需关注'
  }
  return map[riskLevel] || '平静'
}

function formatTime(timeStr) {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date

  // 小于1小时
  if (diff < 3600000) {
    const minutes = Math.floor(diff / 60000)
    return minutes <= 0 ? '刚刚' : `${minutes}分钟前`
  }

  // 小于24小时
  if (diff < 86400000) {
    const hours = Math.floor(diff / 3600000)
    return `${hours}小时前`
  }

  // 大于24小时
  const month = date.getMonth() + 1
  const day = date.getDate()
  return `${month}月${day}日`
}

function logout() {
  authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.welcome-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.welcome-text h2 {
  font-size: 20px;
  margin-bottom: 4px;
}

.welcome-text p {
  font-size: 14px;
  opacity: 0.9;
}

.loading {
  display: flex;
  justify-content: center;
  padding: 60px 0;
}

.card-list {
  margin-top: 16px;
}

.emotion-card {
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.emotion-card:active {
  transform: scale(0.98);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.emotion-tags {
  flex: 1;
  display: flex;
  flex-wrap: wrap;
}

.risk-badge {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  flex-shrink: 0;
  margin-left: 8px;
}

.risk-low {
  background: #e8f5e9;
  color: #4caf50;
}

.risk-medium {
  background: #fff3e0;
  color: #ff9800;
}

.risk-high {
  background: #ffebee;
  color: #f44336;
}

.card-content {
  margin-bottom: 12px;
}

.summary {
  font-size: 14px;
  color: #666;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.time {
  font-size: 12px;
  color: #999;
}
</style>
