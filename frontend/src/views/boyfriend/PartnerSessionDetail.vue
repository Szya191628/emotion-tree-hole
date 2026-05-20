<template>
  <div class="page-container">
    <!-- 导航栏 -->
    <van-nav-bar
      title="情绪详情"
      left-text="返回"
      left-arrow
      @click-left="$router.back()"
    />

    <!-- 加载状态 -->
    <van-loading v-if="loading" class="loading" size="36px" vertical>
      加载中...
    </van-loading>

    <!-- 错误提示 -->
    <van-empty
      v-else-if="error"
      :description="error"
      image="error"
    >
      <van-button round type="primary" size="small" @click="loadData">
        重新加载
      </van-button>
    </van-empty>

    <!-- 内容区域 -->
    <template v-else-if="session">
      <!-- 情绪概览卡片 -->
      <div class="overview-card card">
        <div class="emotion-tags">
          <span
            v-for="tag in session.emotion_labels"
            :key="tag"
            class="emotion-tag primary"
          >
            {{ tag }}
          </span>
        </div>
        <div class="risk-level" :class="getRiskClass(session.risk_level)">
          {{ getRiskText(session.risk_level) }}
        </div>
      </div>

      <!-- 摘要 -->
      <div class="card">
        <div class="section-title">情绪摘要</div>
        <p class="summary-text">{{ session.summary || '暂无摘要' }}</p>
      </div>

      <!-- 触发事件 -->
      <div class="card" v-if="session.trigger_event">
        <div class="section-title">触发事件</div>
        <p class="content-text">{{ session.trigger_event }}</p>
      </div>

      <!-- 核心需求 -->
      <div class="card" v-if="session.core_need">
        <div class="section-title">核心需求</div>
        <p class="content-text">{{ session.core_need }}</p>
      </div>

      <!-- 沟通建议 -->
      <div class="card" v-if="advice">
        <div class="section-title">沟通建议</div>
        <p class="advice-text">{{ advice.partner_advice }}</p>

        <!-- 避免说的话 -->
        <div v-if="advice.avoid_phrases?.length" class="avoid-section">
          <div class="sub-title">避免说这些话：</div>
          <div class="avoid-list">
            <span
              v-for="(phrase, index) in advice.avoid_phrases"
              :key="index"
              class="avoid-tag"
            >
              {{ phrase }}
            </span>
          </div>
        </div>

        <!-- 安抚步骤 -->
        <div v-if="advice.comfort_strategy?.length" class="strategy-section">
          <div class="sub-title">建议沟通步骤：</div>
          <div class="strategy-list">
            <div
              v-for="(step, index) in advice.comfort_strategy"
              :key="index"
              class="strategy-item"
            >
              <span class="step-number">{{ index + 1 }}</span>
              <span class="step-text">{{ step }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 风格回复 -->
      <div class="card" v-if="styleReplies">
        <div class="section-title">参考回复</div>
        <p class="tip-text">选择一条适合你的风格，复制后发送</p>

        <div class="reply-list">
          <!-- 温柔安抚型 -->
          <div class="reply-item" v-if="styleReplies.gentle">
            <div class="reply-header">
              <span class="reply-type gentle">温柔安抚型</span>
              <van-button
                size="mini"
                type="primary"
                plain
                @click="copyText(styleReplies.gentle)"
              >
                复制
              </van-button>
            </div>
            <p class="reply-content">{{ styleReplies.gentle }}</p>
          </div>

          <!-- 真诚道歉型 -->
          <div class="reply-item" v-if="styleReplies.sincere">
            <div class="reply-header">
              <span class="reply-type sincere">真诚道歉型</span>
              <van-button
                size="mini"
                type="primary"
                plain
                @click="copyText(styleReplies.sincere)"
              >
                复制
              </van-button>
            </div>
            <p class="reply-content">{{ styleReplies.sincere }}</p>
          </div>

          <!-- 轻松幽默型 -->
          <div class="reply-item" v-if="styleReplies.humorous">
            <div class="reply-header">
              <span class="reply-type humorous">轻松幽默型</span>
              <van-button
                size="mini"
                type="primary"
                plain
                @click="copyText(styleReplies.humorous)"
              >
                复制
              </van-button>
            </div>
            <p class="reply-content">{{ styleReplies.humorous }}</p>
          </div>

          <!-- 理性解释型 -->
          <div class="reply-item" v-if="styleReplies.rational">
            <div class="reply-header">
              <span class="reply-type rational">理性解释型</span>
              <van-button
                size="mini"
                type="primary"
                plain
                @click="copyText(styleReplies.rational)"
              >
                复制
              </van-button>
            </div>
            <p class="reply-content">{{ styleReplies.rational }}</p>
          </div>
        </div>
      </div>

      <!-- 提示信息 -->
      <div class="tip-card card">
        <van-icon name="info-o" color="#ff9800" />
        <span>以上建议由 AI 生成，仅供参考。最好的沟通是真诚地倾听和理解。</span>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast, showSuccessToast } from 'vant'
import { getSessionDetail, getPartnerAdvice, getStyleReplies } from '../../api/partner'

const route = useRoute()
const router = useRouter()
const sessionId = route.params.sessionId

const loading = ref(false)
const error = ref('')
const session = ref(null)
const advice = ref(null)
const styleReplies = ref(null)

onMounted(() => {
  loadData()
})

async function loadData() {
  loading.value = true
  error.value = ''

  try {
    // 并行请求所有数据
    const [sessionData, adviceData, repliesData] = await Promise.all([
      getSessionDetail(sessionId),
      getPartnerAdvice(sessionId),
      getStyleReplies(sessionId)
    ])

    session.value = sessionData
    advice.value = adviceData
    styleReplies.value = repliesData.style_replies
  } catch (err) {
    console.error('加载数据失败:', err)
    if (err.response?.status === 403) {
      error.value = '无权访问此会话'
    } else if (err.response?.status === 404) {
      error.value = '会话不存在'
    } else {
      error.value = '加载失败，请稍后重试'
    }
  } finally {
    loading.value = false
  }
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
    low: '情绪平静',
    medium: '情绪波动',
    high: '需要关注'
  }
  return map[riskLevel] || '情绪平静'
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text)
    showSuccessToast('已复制')
  } catch {
    // 降级方案
    const textarea = document.createElement('textarea')
    textarea.value = text
    textarea.style.position = 'fixed'
    textarea.style.opacity = '0'
    document.body.appendChild(textarea)
    textarea.select()
    document.execCommand('copy')
    document.body.removeChild(textarea)
    showSuccessToast('已复制')
  }
}
</script>

<style scoped>
.loading {
  display: flex;
  justify-content: center;
  padding: 60px 0;
}

.overview-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
}

.emotion-tags {
  display: flex;
  flex-wrap: wrap;
  flex: 1;
}

.risk-level {
  font-size: 12px;
  padding: 4px 12px;
  border-radius: 4px;
  flex-shrink: 0;
  margin-left: 12px;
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

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
}

.section-title::before {
  content: '';
  display: inline-block;
  width: 3px;
  height: 16px;
  background: #4caf50;
  margin-right: 8px;
  border-radius: 2px;
}

.sub-title {
  font-size: 14px;
  font-weight: 500;
  color: #666;
  margin: 12px 0 8px;
}

.summary-text,
.content-text,
.advice-text {
  font-size: 14px;
  color: #333;
  line-height: 1.8;
}

.advice-text {
  background: #f5f5f5;
  padding: 12px;
  border-radius: 8px;
}

.avoid-section {
  margin-top: 16px;
}

.avoid-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.avoid-tag {
  font-size: 12px;
  padding: 4px 10px;
  background: #ffebee;
  color: #f44336;
  border-radius: 4px;
}

.strategy-list {
  margin-top: 8px;
}

.strategy-item {
  display: flex;
  align-items: flex-start;
  padding: 8px 0;
  border-bottom: 1px solid #f5f5f5;
}

.strategy-item:last-child {
  border-bottom: none;
}

.step-number {
  width: 24px;
  height: 24px;
  background: #4caf50;
  color: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  margin-right: 12px;
  flex-shrink: 0;
}

.step-text {
  font-size: 14px;
  color: #333;
  line-height: 1.6;
}

.tip-text {
  font-size: 12px;
  color: #999;
  margin-bottom: 16px;
}

.reply-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.reply-item {
  background: #f9f9f9;
  border-radius: 8px;
  padding: 12px;
}

.reply-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.reply-type {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
}

.reply-type.gentle {
  background: #e8f5e9;
  color: #4caf50;
}

.reply-type.sincere {
  background: #e3f2fd;
  color: #2196f3;
}

.reply-type.humorous {
  background: #fff3e0;
  color: #ff9800;
}

.reply-type.rational {
  background: #f3e5f5;
  color: #9c27b0;
}

.reply-content {
  font-size: 14px;
  color: #333;
  line-height: 1.8;
}

.tip-card {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  background: #fff8e1;
  margin-top: 16px;
  margin-bottom: 24px;
}

.tip-card span {
  font-size: 12px;
  color: #666;
  line-height: 1.6;
}
</style>
