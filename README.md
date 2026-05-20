# 情绪树洞 - 情侣情绪沟通辅助系统

一款情侣情绪沟通辅助产品，帮助女生安全表达情绪，帮助男生理解女生真正想要什么。

## 项目背景

情侣之间常常因为沟通不畅产生误解。女生需要一个安全的情绪出口，男生需要理解女生情绪背后的真实需求。情绪树洞通过 AI 作为"情绪翻译官"，帮助双方更好地沟通。

## 核心功能

### 女生端
- **情绪倾诉**：安全的情绪树洞，AI 陪伴共情
- **情绪分析**：自动识别情绪标签、触发事件、核心需求
- **风险检测**：识别高风险内容，提供安全引导
- **隐私控制**：支持多种分享级别（私密/摘要/部分/完整）

### 男生端
- **情绪卡片**：查看女生授权分享的情绪摘要
- **沟通建议**：AI 生成的个性化沟通策略
- **风格回复**：4 种风格的参考回复（温柔/真诚/幽默/理性）
- **一键复制**：快速复制回复发送给女朋友

### AI 智能体
- **情绪翻译**：将女生的情绪翻译成男生能理解的语言
- **沟通教练**：提供专业的恋爱沟通建议
- **风险守护**：识别潜在心理危机，提供安全引导

## 技术栈

| 层 | 技术 | 说明 |
|---|---|---|
| 后端框架 | FastAPI | Python 异步 Web 框架 |
| ORM | SQLAlchemy 2.0 | 数据库对象关系映射 |
| 数据库 | SQLite / MySQL | 开发用 SQLite，生产用 MySQL |
| 认证 | JWT | python-jose + passlib + bcrypt |
| AI 框架 | LangGraph | 状态图驱动的 AI 工作流 |
| LLM | 小米 MIMO | mimo-v2.5-pro 模型 |
| 前端框架 | Vue 3 | Composition API |
| UI 组件 | Vant 4 | 移动端组件库 |
| 构建工具 | Vite | 快速前端构建 |

## 后端架构

```
backend/
├── app/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 配置管理
│   ├── database.py          # 数据库连接
│   ├── dependencies.py      # 依赖注入
│   ├── models/              # 数据库模型
│   ├── schemas/             # Pydantic 模型
│   ├── api/                 # API 路由
│   ├── services/            # 业务逻辑
│   ├── agent/               # LangGraph 智能体
│   └── core/                # 核心工具
├── .env                     # 环境变量（不提交 Git）
└── requirements.txt         # Python 依赖
```

## LangGraph 工作流

```
START
  → receive_input（接收输入）
  → risk_check（风险检测）
    ├── high → safety_response → save → END
    └── normal → emotion_analyze → empathy_chat → summary
                  → partner_advice → style_reply
                  → privacy_decision
                    ├── share → save → END
                    └── private → save → END
```

## 前端页面

| 页面 | 路由 | 说明 |
|------|------|------|
| 登录页 | /login | 用户登录 |
| 注册页 | /register | 用户注册 |
| 女生首页 | /girl | 情绪倾诉入口 |
| 男生首页 | /partner | 情绪卡片列表 |
| 男生详情页 | /partner/sessions/:id | 沟通建议和风格回复 |

## API 接口

### 认证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/auth/register | 用户注册 |
| POST | /api/auth/login | 用户登录 |

### 情侣关系接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/couples/bind | 绑定情侣 |
| DELETE | /api/couples/unbind | 解绑情侣 |
| GET | /api/couples/status | 查询绑定状态 |

### 女生端接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/emotion/sessions | 创建倾诉会话 |
| POST | /api/emotion/sessions/{id}/messages | 发送消息 |
| GET | /api/emotion/sessions | 获取会话列表 |
| GET | /api/emotion/sessions/{id} | 获取会话详情 |
| POST | /api/emotion/sessions/{id}/share | 分享给男生 |
| DELETE | /api/emotion/sessions/{id}/share | 撤回分享 |

### 男生端接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/partner/shared-cards | 获取分享卡片列表 |
| GET | /api/partner/sessions/{id} | 获取会话详情 |
| GET | /api/partner/sessions/{id}/advice | 获取沟通建议 |
| GET | /api/partner/sessions/{id}/replies | 获取风格回复 |

## 环境变量配置

在 `backend/.env` 文件中配置：

```bash
# LLM 提供商：mock / deepseek / mimo
LLM_PROVIDER=mimo

# 小米 MIMO API 配置
MIMO_API_KEY=your_api_key_here
MIMO_BASE_URL=https://token-plan-cn.xiaomimimo.com/v1
MIMO_MODEL=mimo-v2.5-pro

# 数据库配置
DATABASE_URL=sqlite:///./emotion_tree_hole.db

# JWT 配置
SECRET_KEY=your-secret-key-here
```

## 启动方式

### 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

## 测试流程

1. **注册账号**：分别注册女生和男生账号
2. **绑定情侣**：女生发起绑定，获取对方 user_id
3. **女生倾诉**：创建会话，发送消息，查看 AI 回复
4. **分享会话**：女生选择分享类型，分享给男生
5. **男生查看**：男生查看情绪卡片、沟通建议、风格回复
6. **权限测试**：验证撤回后男生无法访问

## 项目亮点

1. **AI 情绪翻译**：将女生的情绪翻译成男生能理解的语言
2. **隐私保护**：多级隐私控制，女生完全掌控分享范围
3. **风险守护**：识别高风险内容，提供安全引导
4. **个性化建议**：基于具体情境生成沟通建议
5. **多风格回复**：4 种风格可选，适应不同性格
6. **数据库缓存**：LLM 结果缓存，避免重复调用
7. **优雅降级**：LLM 调用失败时返回兜底结果

## 开发进度

- [x] S1: 基础骨架（用户认证、情侣绑定）
- [x] S2: 女生端核心（情绪倾诉、AI 共情）
- [x] S3: 男生端核心（情绪卡片、沟通建议）
- [x] S4: 前端页面（Vue 3 + Vant）
- [x] S5: 真实 LLM 集成（小米 MIMO）
- [x] S6: 产品稳定性优化

## License

MIT
