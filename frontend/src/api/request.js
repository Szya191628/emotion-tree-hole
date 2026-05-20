import axios from 'axios'
import { showToast } from 'vant'
import router from '../router'

// 创建 axios 实例
const request = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    // 从 localStorage 获取 token
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    const { response } = error

    if (response) {
      switch (response.status) {
        case 401:
          showToast('请先登录')
          localStorage.removeItem('token')
          localStorage.removeItem('user')
          router.push('/login')
          break
        case 403:
          showToast('无权访问')
          break
        case 404:
          showToast('资源不存在')
          break
        case 422:
          showToast(response.data?.detail || '请求参数错误')
          break
        default:
          showToast(response.data?.detail || '请求失败')
      }
    } else {
      showToast('网络错误，请稍后重试')
    }

    return Promise.reject(error)
  }
)

export default request
