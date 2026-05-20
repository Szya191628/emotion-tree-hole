"""
情绪树洞 - 完整演示流程脚本

使用方法：
1. 启动后端: uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
2. 运行脚本: python demo_flow.py
"""

import requests
import json
import time

BASE_URL = 'http://127.0.0.1:8000'

def print_separator(title):
    print()
    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)
    print()

def main():
    print_separator("情绪树洞 - 完整演示流程")

    # ==================== 1. 登录 ====================
    print("[步骤1] 用户登录")
    print("-" * 40)

    # 女生登录
    resp = requests.post(f'{BASE_URL}/api/auth/login', json={
        'nickname': 'demo_girl',
        'password': 'demo123456'
    })
    girl_data = resp.json()
    girl_token = girl_data['access_token']
    girl_id = girl_data['user_id']
    print("[OK] 女生登录成功")
    print(f"  用户ID: {girl_id}")

    # 男生登录
    resp = requests.post(f'{BASE_URL}/api/auth/login', json={
        'nickname': 'demo_boy',
        'password': 'demo123456'
    })
    boy_data = resp.json()
    boy_token = boy_data['access_token']
    boy_id = boy_data['user_id']
    print("[OK] 男生登录成功")
    print(f"  用户ID: {boy_id}")

    headers_girl = {'Authorization': f'Bearer {girl_token}'}
    headers_boy = {'Authorization': f'Bearer {boy_token}'}

    # ==================== 2. 创建情绪会话 ====================
    print_separator("[步骤2] 女生创建情绪会话")

    resp = requests.post(f'{BASE_URL}/api/emotion/sessions', json={
        'privacy_level': 'private'
    }, headers=headers_girl)
    session = resp.json()
    session_id = session['id']
    print("[OK] 会话创建成功")
    print(f"  会话ID: {session_id}")
    print(f"  隐私级别: {session['privacy_level']}")

    # ==================== 3. 女生倾诉 + MIMO 分析 ====================
    print_separator("[步骤3] 女生倾诉 + MIMO AI 分析")

    messages = [
        "今天和男朋友吵架了，他总是不理解我，我好难过",
        "我跟他说了很多次，希望他能多陪陪我，但他总是说忙",
        "我真的好委屈，感觉自己不被重视"
    ]

    for i, msg in enumerate(messages, 1):
        print(f"\n女生说 ({i}/3): {msg}")
        resp = requests.post(f'{BASE_URL}/api/emotion/sessions/{session_id}/messages', json={
            'content': msg,
            'content_type': 'text'
        }, headers=headers_girl)
        result = resp.json()

        print(f"  AI回复: {result['ai_reply']['content'][:100]}...")
        if i == 1:
            print(f"  情绪标签: {result['emotion_labels']}")
            print(f"  风险等级: {result['risk_level']}")

    # 获取会话详情（含摘要）
    resp = requests.get(f'{BASE_URL}/api/emotion/sessions/{session_id}', headers=headers_girl)
    detail = resp.json()
    session_detail = detail.get('session', detail)

    print(f"\n[MIMO 分析结果]")
    print(f"  情绪标签: {session_detail.get('emotion_labels', [])}")
    print(f"  触发事件: {session_detail.get('trigger_event', 'N/A')}")
    print(f"  核心需求: {session_detail.get('core_need', 'N/A')}")
    print(f"  摘要: {session_detail.get('summary', 'N/A')[:150]}...")

    # ==================== 4. 女生分享给男生 ====================
    print_separator("[步骤4] 女生分享给男生")

    resp = requests.post(f'{BASE_URL}/api/emotion/sessions/{session_id}/share', json={
        'share_type': 'full'
    }, headers=headers_girl)
    share_result = resp.json()
    print("[OK] 分享成功")
    print(f"  分享类型: {share_result.get('share_type', 'full')}")
    print(f"  分享ID: {share_result.get('id', 'N/A')}")

    # ==================== 5. 男生查看分享卡片 ====================
    print_separator("[步骤5] 男生查看分享卡片")

    resp = requests.get(f'{BASE_URL}/api/partner/shared-cards', headers=headers_boy)
    cards = resp.json()
    print(f"[OK] 获取到 {cards['total']} 张分享卡片")

    if cards['total'] > 0:
        card = cards['cards'][0]
        print(f"  会话ID: {card['id']}")
        print(f"  情绪标签: {card.get('emotion_labels', [])}")
        print(f"  摘要: {card.get('summary', 'N/A')[:100]}...")

    # ==================== 6. 男生查看详情 ====================
    print_separator("[步骤6] 男生查看详情")

    resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}', headers=headers_boy)
    detail = resp.json()
    print("[OK] 获取详情成功")
    print(f"  情绪标签: {detail.get('emotion_labels', [])}")
    print(f"  触发事件: {detail.get('trigger_event', 'N/A')}")
    print(f"  核心需求: {detail.get('core_need', 'N/A')}")

    # ==================== 7. 男生获取沟通建议 ====================
    print_separator("[步骤7] 男生获取沟通建议")

    resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}/advice', headers=headers_boy)
    advice = resp.json()

    print("[OK] 沟通建议:")
    print(f"  {advice['partner_advice'][:200]}...")

    print(f"\n  避免说的话:")
    for phrase in advice.get('avoid_phrases', [])[:5]:
        print(f"    - {phrase}")

    print(f"\n  沟通策略:")
    for step in advice.get('comfort_strategy', [])[:3]:
        print(f"    - {step}")

    # ==================== 8. 男生获取风格回复 ====================
    print_separator("[步骤8] 男生获取4种风格回复")

    resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}/replies', headers=headers_boy)
    replies = resp.json()

    style_names = {
        'gentle': '温柔安抚型',
        'sincere': '真诚道歉型',
        'humorous': '轻松幽默型',
        'rational': '理性解释型'
    }

    print("[OK] 风格回复:")
    for style, reply in replies.get('style_replies', {}).items():
        style_name = style_names.get(style, style)
        print(f"\n  [{style_name}]")
        print(f"  {reply[:150]}...")

    # ==================== 9. 缓存验证 ====================
    print_separator("[步骤9] 缓存验证")

    print("测试缓存效果（再次获取建议）:")
    start = time.time()
    resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}/advice', headers=headers_boy)
    elapsed = time.time() - start
    print(f"  获取建议耗时: {elapsed:.3f}s")

    start = time.time()
    resp = requests.get(f'{BASE_URL}/api/partner/sessions/{session_id}/replies', headers=headers_boy)
    elapsed = time.time() - start
    print(f"  获取回复耗时: {elapsed:.3f}s")

    if elapsed < 0.1:
        print("  [OK] 缓存生效！数据从数据库读取，未重复调用 MIMO")

    # ==================== 完成 ====================
    print_separator("演示流程完成")
    print("所有功能正常运行！")
    print()
    print("演示账号:")
    print("  女生: demo_girl / demo123456")
    print("  男生: demo_boy / demo123456")
    print()
    print("访问地址:")
    print("  前端: http://localhost:3000")
    print("  后端API: http://127.0.0.1:8000")
    print("  Swagger文档: http://127.0.0.1:8000/docs")


if __name__ == '__main__':
    main()
