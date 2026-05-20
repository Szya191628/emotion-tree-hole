import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, register as registerApi } from '../api/auth'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const isBoy = computed(() => user.value?.gender_role === 'boyfriend')
  const isGirl = computed(() => user.value?.gender_role === 'girlfriend')

  async function login(nickname, password) {
    const data = await loginApi({ nickname, password })
    token.value = data.access_token
    user.value = {
      id: data.user_id,
      nickname: data.nickname,
      gender_role: data.gender_role
    }
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user', JSON.stringify(user.value))
    return data
  }

  async function register(nickname, password, gender_role) {
    const data = await registerApi({ nickname, password, gender_role })
    token.value = data.access_token
    user.value = {
      id: data.user_id,
      nickname: data.nickname,
      gender_role: data.gender_role
    }
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user', JSON.stringify(user.value))
    return data
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  return {
    token,
    user,
    isLoggedIn,
    isBoy,
    isGirl,
    login,
    register,
    logout
  }
})
