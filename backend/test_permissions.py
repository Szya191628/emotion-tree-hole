"""
权限测试 - 全场景覆盖
"""

import requests
import json

BASE_URL = 'http://127.0.0.1:8003'

print('=' * 70)
print('权限测试 - 全场景覆盖')
print('=' * 70)
print()

# 登录已有账号
print('=== 准备工作：登录账号 ===')
resp = requests.post(f'{BASE_URL}/api/auth/login', json={'nickname': 'testgirl_share', 'password': '123456'})
girl_token = resp.json()['access_token']
girl_id = resp.json()['user_id']

resp = requests.post(f'{BASE_URL}/api/auth/login', json={'nickname': 'testboy_share', 'password': '123456'})
boy_token = resp.json()['access_token']
boy_id = resp.json()['user_id']

# 注册一个无关用户
resp = requests.post(f'{BASE_URL}/api/auth/register', json={
    'nickname': 'unrelated_user', 'password': '123456', 'gender_role': 'boyfriend'
})
if resp.status_code == 200:
    unrelated_token = resp.json()['access_token']
else:
    resp = requests.post(f'{BASE_URL}/api/auth/login', json={'nickname': 'unrelated_user', 'password': '123456'})
    unrelated_token = resp.json()['access_token']

headers_girl = {'Authorization': f'Bearer {girl_token}'}
headers_boy = {'Authorization': f'Bearer {boy_token}'}
headers_unrelated = {'Authorization': f'Bearer {unrelated_token}'}

# 创建会话并发送消息
print('创建会话并发送消息...')
resp = requests.post(f'{BASE_URL}/api/emotion/sessions', json={'privacy_level': 'private'}, headers=headers_girl)
session_id = resp.json()['id']
requests.post(f'{BASE_URL}/api/emotion/sessions/{session_id}/messages', json={
    'content': '今天心情不好，感觉很委屈', 'content_type': 'text'
}, headers=headers_girl)
print(f'会话 ID: {session_id}')
print()

# ==================== 测试开始 ====================

print('=' * 70)
print('场景 1: 女生本人访问自己的 session')
print('预期: 允许')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}', headers=headers_girl)
print(f'状态码: {resp.status_code}')
if resp.status_code == 200:
    print('结果: 允许访问')
else:
    print(f'结果: 拒绝 - {resp.json()["detail"]}')
print()

# 场景 2: 未分享前，男生访问
print('=' * 70)
print('场景 2: 未分享时，男生访问 session')
print('预期: 拒绝')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}', headers=headers_boy)
print(f'状态码: {resp.status_code}')
if resp.status_code == 403:
    print('结果: 正确拒绝')
    print(f'错误信息: {resp.json()["detail"]}')
elif resp.status_code == 200:
    print('结果: 不应该允许访问！')
else:
    print(f'结果: 状态码 {resp.status_code}')
print()

# 场景 3: 无关用户访问
print('=' * 70)
print('场景 3: 无关用户访问 session')
print('预期: 拒绝')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}', headers=headers_unrelated)
print(f'状态码: {resp.status_code}')
if resp.status_code == 403:
    print('结果: 正确拒绝')
    print(f'错误信息: {resp.json()["detail"]}')
elif resp.status_code == 200:
    print('结果: 不应该允许访问！')
else:
    print(f'结果: 状态码 {resp.status_code}')
print()

# 场景 4: 未登录用户访问
print('=' * 70)
print('场景 4: 未登录用户访问 session')
print('预期: 拒绝')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}')
print(f'状态码: {resp.status_code}')
if resp.status_code == 401:
    print('结果: 正确拒绝')
    print(f'错误信息: {resp.json()["detail"]}')
elif resp.status_code == 200:
    print('结果: 不应该允许访问！')
else:
    print(f'结果: 状态码 {resp.status_code}')
print()

# 分享给男生
print('=' * 70)
print('操作: 女生分享 session 给男生')
print('=' * 70)
resp = requests.post(f'{BASE_URL}/api/emotion/sessions/{session_id}/share', json={'share_type': 'partial'}, headers=headers_girl)
print(f'分享状态码: {resp.status_code}')
print()

# 场景 5: 分享后，男生访问
print('=' * 70)
print('场景 5: 分享后，男生访问 session')
print('预期: 允许')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}', headers=headers_boy)
print(f'状态码: {resp.status_code}')
if resp.status_code == 200:
    detail = resp.json()
    print('结果: 允许访问')
    print(f'情绪标签: {detail["emotion_labels"]}')
    print(f'沟通建议: {detail["partner_advice"][:60]}...')
else:
    print(f'结果: 拒绝 - {resp.json()["detail"]}')
print()

# 场景 6: 分享后，无关用户仍然不能访问
print('=' * 70)
print('场景 6: 分享后，无关用户访问')
print('预期: 拒绝')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}', headers=headers_unrelated)
print(f'状态码: {resp.status_code}')
if resp.status_code == 403:
    print('结果: 正确拒绝')
else:
    print(f'结果: 状态码 {resp.status_code}')
print()

# 场景 7: 撤回分享
print('=' * 70)
print('场景 7: 女生撤回分享')
print('=' * 70)
resp = requests.delete(f'{BASE_URL}/api/emotion/sessions/{session_id}/share', headers=headers_girl)
print(f'撤回状态码: {resp.status_code}')
if resp.status_code == 200:
    print(f'撤回结果: {resp.json()["message"]}')
print()

# 场景 8: 撤回后，男生再次访问（关键测试！）
print('=' * 70)
print('场景 8: 撤回分享后，男生再次访问（关键测试）')
print('预期: 拒绝')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}', headers=headers_boy)
print(f'状态码: {resp.status_code}')
if resp.status_code == 403:
    print('结果: 正确拒绝！撤回后男生无法访问')
    print(f'错误信息: {resp.json()["detail"]}')
elif resp.status_code == 200:
    print('结果: 严重 Bug！撤回后男生仍然可以访问！')
else:
    print(f'结果: 状态码 {resp.status_code}')
print()

# 场景 9: 撤回后，男生获取沟通建议
print('=' * 70)
print('场景 9: 撤回后，男生获取沟通建议')
print('预期: 拒绝')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}/advice', headers=headers_boy)
print(f'状态码: {resp.status_code}')
if resp.status_code == 403:
    print('结果: 正确拒绝')
else:
    print(f'结果: 状态码 {resp.status_code}')
print()

# 场景 10: 撤回后，男生获取风格回复
print('=' * 70)
print('场景 10: 撤回后，男生获取风格回复')
print('预期: 拒绝')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}/replies', headers=headers_boy)
print(f'状态码: {resp.status_code}')
if resp.status_code == 403:
    print('结果: 正确拒绝')
else:
    print(f'结果: 状态码 {resp.status_code}')
print()

# 场景 11: 撤回后，男生的卡片列表应该为空
print('=' * 70)
print('场景 11: 撤回后，男生的卡片列表')
print('预期: 该会话不再出现在列表中')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/shared-cards', headers=headers_boy)
print(f'状态码: {resp.status_code}')
if resp.status_code == 200:
    cards = resp.json()
    found = any(c['id'] == session_id for c in cards['cards'])
    if found:
        print('结果: Bug！撤回的会话仍然出现在卡片列表中！')
    else:
        print(f'结果: 撤回的会话不在列表中（列表共 {cards["total"]} 张卡片）')
print()

# 场景 12: 重新分享后，男生又可以访问
print('=' * 70)
print('场景 12: 重新分享后，男生再次访问')
print('预期: 允许')
print('=' * 70)
resp = requests.post(f'{BASE_URL}/api/emotion/sessions/{session_id}/share', json={'share_type': 'full'}, headers=headers_girl)
print(f'重新分享: {resp.status_code}')
resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}', headers=headers_boy)
print(f'状态码: {resp.status_code}')
if resp.status_code == 200:
    print('结果: 重新分享后男生可以访问')
else:
    print(f'结果: 拒绝 - {resp.json()["detail"]}')
print()

# 场景 13: 不存在的 session
print('=' * 70)
print('场景 13: 访问不存在的 session')
print('预期: 404')
print('=' * 70)
resp = requests.get(f'{BASE_URL}/api/partner/sessions/non-existent-id', headers=headers_boy)
print(f'状态码: {resp.status_code}')
if resp.status_code == 404:
    print('结果: 正确返回 404')
    print(f'错误信息: {resp.json()["detail"]}')
print()

print('=' * 70)
print('权限测试完成')
print('=' * 70)
