import request from './request'

/**
 * 用户登录
 * @param {Object} data - { nickname, password }
 */
export function login(data) {
  return request.post('/auth/login', data)
}

/**
 * 用户注册
 * @param {Object} data - { nickname, password, gender_role }
 */
export function register(data) {
  return request.post('/auth/register', data)
}
