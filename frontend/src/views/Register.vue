<template>
  <div class="register-container">
    <div class="register-header">
      <h1 class="register-title">注册账号</h1>
      <p class="register-subtitle">加入情绪树洞</p>
    </div>

    <div class="register-form">
      <van-form @submit="onSubmit">
        <van-cell-group inset>
          <van-field
            v-model="form.nickname"
            name="nickname"
            label="昵称"
            placeholder="请输入昵称"
            :rules="[{ required: true, message: '请输入昵称' }]"
          />
          <van-field
            v-model="form.password"
            type="password"
            name="password"
            label="密码"
            placeholder="请输入密码"
            :rules="[{ required: true, message: '请输入密码' }]"
          />
          <van-field
            name="gender_role"
            label="角色"
          >
            <template #input>
              <van-radio-group v-model="form.gender_role" direction="horizontal">
                <van-radio name="girlfriend">女生</van-radio>
                <van-radio name="boyfriend">男生</van-radio>
              </van-radio-group>
            </template>
          </van-field>
        </van-cell-group>

        <div class="register-actions">
          <van-button
            round
            block
            type="primary"
            native-type="submit"
            :loading="loading"
            loading-text="注册中..."
          >
            注册
          </van-button>

          <van-button
            round
            block
            plain
            type="primary"
            class="login-btn"
            @click="$router.push('/login')"
          >
            已有账号？去登录
          </van-button>
        </div>
      </van-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { showToast } from 'vant'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(false)
const form = reactive({
  nickname: '',
  password: '',
  gender_role: 'girlfriend'
})

async function onSubmit() {
  loading.value = true
  try {
    await authStore.register(form.nickname, form.password, form.gender_role)
    showToast('注册成功')

    // 根据角色跳转
    if (authStore.isBoy) {
      router.push('/partner')
    } else {
      router.push('/girl')
    }
  } catch (error) {
    console.error('注册失败:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.register-header {
  text-align: center;
  margin-bottom: 40px;
  color: #fff;
}

.register-title {
  font-size: 28px;
  font-weight: 600;
  margin-bottom: 8px;
}

.register-subtitle {
  font-size: 14px;
  opacity: 0.8;
}

.register-form {
  width: 100%;
  max-width: 400px;
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.register-actions {
  margin-top: 24px;
  padding: 0 16px;
}

.login-btn {
  margin-top: 12px;
}
</style>
