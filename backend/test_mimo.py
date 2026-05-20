"""
MIMO LLM 集成测试
"""

import requests
import json

BASE_URL = 'http://127.0.0.1:8004'

print('=' * 70)
print('小米 MIMO LLM 集成测试')
print('=' * 70)
print()

# 检查配置
print('=== 检查配置 ===')
from app.config import settings
print(f'LLM_PROVIDER: {settings.LLM_PROVIDER}')
print(f'MIMO_API_KEY: {settings.MIMO_API_KEY[:10]}...' if settings.MIMO_API_KEY else 'MIMO_API_KEY: 未配置')
print(f'MIMO_BASE_URL: {settings.MIMO_BASE_URL}')
print(f'MIMO_MODEL: {settings.MIMO_MODEL}')
print()

# 1. 登录账号
print('=== 1. 登录账号 ===')
resp = requests.post(f'{BASE_URL}/api/auth/login', json={'nickname': 'testgirl_share', 'password': '123456'})
girl_token = resp.json()['access_token']
girl_id = resp.json()['user_id']
print(f'女生登录成功: {girl_id}')

resp = requests.post(f'{BASE_URL}/api/auth/login', json={'nickname': 'testboy_share', 'password': '123456'})
boy_token = resp.json()['access_token']
boy_id = resp.json()['user_id']
print(f'男生登录成功: {boy_id}')

headers_girl = {'Authorization': f'Bearer {girl_token}'}
headers_boy = {'Authorization': f'Bearer {boy_token}'}

# 2. 女生创建 emotion session
print()
print('=== 2. 女生创建 emotion session ===')
resp = requests.post(f'{BASE_URL}/api/emotion/sessions', json={'privacy_level': 'private'}, headers=headers_girl)
session_id = resp.json()['id']
print(f'创建会话成功: {session_id}')

# 3. 女生发送消息（触发 MIMO 分析）
print()
print('=== 3. 女生发送消息（触发 MIMO 分析）===')
resp = requests.post(f'{BASE_URL}/api/emotion/sessions/{session_id}/messages', json={
    'content': '今天和男朋友吵架了，他总是不理解我，我好难过，感觉很委屈',
    'content_type': 'text'
}, headers=headers_girl)
msg_data = resp.json()

print(f'状态码: {resp.status_code}')
print(f'情绪标签: {msg_data["emotion_labels"]}')
print(f'风险等级: {msg_data["risk_level"]}')
print(f'AI回复: {msg_data["ai_reply"]["content"][:150]}...')

# 4. 获取会话详情
print()
print('=== 4. 检查 MIMO 生成的摘要 ===')
resp = requests.get(f'{BASE_URL}/api/emotion/sessions/{session_id}', headers=headers_girl)
session_data = resp.json()

print(f'摘要: {session_data.get("summary", "")[:150]}...')
print(f'触发事件: {session_data.get("trigger_event", "")}')
print(f'核心需求: {session_data.get("core_need", "")}')

# 5. 女生分享给男生
print()
print('=== 5. 女生分享给男生 ===')
resp = requests.post(f'{BASE_URL}/api/emotion/sessions/{session_id}/share', json={'share_type': 'full'}, headers=headers_girl)
print(f'分享状态码: {resp.status_code}')

# 6. 男生获取沟通建议（MIMO 生成）
print()
print('=== 6. 男生获取沟通建议（MIMO 生成）===')
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}/advice', headers=headers_boy)
advice = resp.json()

print(f'状态码: {resp.status_code}')
print(f'建议: {advice["partner_advice"][:200]}...')
print(f'避免说的话: {advice["avoid_phrases"][:3]}')
print(f'沟通步骤: {advice["comfort_strategy"][:2]}')

# 7. 男生获取风格回复（MIMO 生成）
print()
print('=== 7. 男生获取风格回复（MIMO 生成）===')
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}/replies', headers=headers_boy)
replies = resp.json()

print(f'状态码: {resp.status_code}')
for style, reply in replies['style_replies'].items():
    print(f'{style}: {reply[:80]}...')

print()
print('=' * 70)
print('MIMO LLM 集成测试完成')
print('=' * 70)
