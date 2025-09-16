# Telegram AI客服 MVP版本

## 项目概述

这是一个简化的Telegram AI客服系统，专注于核心功能：
- Telegram自动对话
- 本地JSON知识库匹配
- LLM智能回复
- 无匹配时引导人工客服

## 架构设计

### 核心模块
```
mvp_telegram_bot/
├── bot/                    # 机器人核心
│   ├── telegram_bot.py     # 主机器人逻辑
│   ├── message_handler.py  # 消息处理器
│   └── config.py          # 配置管理
├── knowledge/             # 知识库模块
│   ├── kb_manager.py      # 知识库管理器
│   ├── text_matcher.py    # 文本匹配器
│   └── data/              # JSON数据存储
│       ├── knowledge.json # 知识库数据
│       └── conversations.json # 对话记录
├── llm/                   # LLM调用模块
│   ├── client.py          # LLM客户端
│   └── prompts.py         # 提示词模板
├── frontend/              # Next.js前端（可选）
│   ├── pages/
│   ├── components/
│   └── package.json
├── scripts/               # 启动脚本
│   ├── start.py           # 统一启动脚本
│   └── setup.py           # 环境设置
├── requirements.txt       # Python依赖
└── package.json          # Node.js依赖（如需前端）
```

### 技术栈

**后端（Python）：**
- python-telegram-bot: Telegram机器人框架
- requests: HTTP请求库
- json: 数据存储（Python内置）
- logging: 日志记录（Python内置）

**前端（可选）：**
- Next.js: React框架
- Tailwind CSS: 样式框架

### 数据存储结构

**knowledge.json:**
```json
{
  "documents": [
    {
      "id": "doc_001",
      "title": "文档标题",
      "content": "文档内容",
      "keywords": ["关键词1", "关键词2"],
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

**conversations.json:**
```json
{
  "conversations": [
    {
      "id": "conv_001",
      "user_id": "123456789",
      "messages": [
        {
          "timestamp": "2024-01-01T00:00:00Z",
          "user_message": "用户问题",
          "bot_response": "机器人回复",
          "matched_doc_id": "doc_001",
          "similarity_score": 0.85
        }
      ]
    }
  ]
}
```

## 核心流程

1. **消息接收**: Telegram Bot接收用户消息
2. **知识库匹配**: 在JSON文件中搜索相关内容
3. **相似度判断**: 计算文本相似度分数
4. **响应生成**:
   - 相似度 > 0.3: 使用LLM基于知识库生成回复
   - 相似度 ≤ 0.3: 引导转人工客服
5. **记录对话**: 保存对话历史到JSON文件

## 启动方式

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入必要的API密钥

# 启动服务
python scripts/start.py
```

## 配置说明

在 `.env` 文件中配置：
```
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
DEEPSEEK_API_KEY=your_deepseek_api_key
SIMILARITY_THRESHOLD=0.3
LOG_LEVEL=INFO
```

## 特性

- ✅ 轻量级架构，启动快速
- ✅ 本地JSON存储，无需数据库
- ✅ 简单的文本匹配算法
- ✅ 统一的服务启动脚本
- ✅ 可选的Next.js管理界面
- ✅ 完整的对话记录
- ✅ 灵活的相似度阈值配置

## 扩展性

虽然是MVP版本，但保留了良好的扩展性：
- 可轻松添加新的LLM提供商
- 支持多种文本匹配算法
- 前端界面可独立开发和部署
- JSON数据可迁移到数据库