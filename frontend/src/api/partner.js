import request from './request'

/**
 * 获取分享卡片列表
 */
export function getSharedCards() {
  return request.get('/partner/shared-cards')
}

/**
 * 获取会话详情
 * @param {string} sessionId
 */
export function getSessionDetail(sessionId) {
  return request.get(`/partner/sessions/${sessionId}`)
}

/**
 * 获取沟通建议
 * @param {string} sessionId
 */
export function getPartnerAdvice(sessionId) {
  return request.get(`/partner/sessions/${sessionId}/advice`)
}

/**
 * 获取风格回复
 * @param {string} sessionId
 */
export function getStyleReplies(sessionId) {
  return request.get(`/partner/sessions/${sessionId}/replies`)
}
