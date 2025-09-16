# 人工介入系统设计方案

## 1. 系统架构分析

### 1.1 现有系统组件
- **Flask Web应用**: 基于Flask框架的Web管理界面
- **Telegram机器人**: 基于python-telegram-bot的消息处理系统
- **数据库模型**: SQLAlchemy ORM，包含用户、知识库、会话状态等模型
- **知识库处理器**: 文档处理和向量检索系统
- **人工介入组件**: 已有基础的协调器和检测器组件

### 1.2 现有数据库模型
- `User`: 用户认证和管理
- `KBFile`: 知识库文件管理
- `KBChunk`: 知识库文本块
- `GroupSessionState`: 群组会话状态
- `KBPendingUpdate`: 待审核知识库更新

## 2. 人工介入功能技术方案

### 2.1 核心功能模块

#### 2.1.1 转接请求管理
- **功能**: 创建、查询、更新转接请求
- **数据模型**: `HandoverRequest` 表
- **状态流转**: 发起 → 评估 → 分配 → 处理 → 完成

#### 2.1.2 客服人员管理
- **功能**: 客服账户管理、在线状态、工作负载
- **数据模型**: 扩展 `User` 表，新增 `Agent` 表
- **分配策略**: 负载均衡、技能匹配、优先级排序

#### 2.1.3 会话接管系统
- **功能**: AI与人工客服的无缝切换
- **实现方式**: 会话状态管理、消息路由控制
- **上下文传递**: 完整的对话历史和用户信息

#### 2.1.4 审核与监控
- **功能**: 服务质量监控、满意度评价、绩效统计
- **数据模型**: `HandoverLog`、`QualityAssessment` 表
- **报表系统**: 实时仪表板、历史数据分析

### 2.2 数据库设计

#### 2.2.1 新增数据表

```sql
-- 客服人员表
CREATE TABLE agents (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    agent_name VARCHAR(100),
    status VARCHAR(20), -- online, offline, busy
    skills TEXT, -- JSON格式技能标签
    max_concurrent_sessions INTEGER DEFAULT 5,
    current_sessions INTEGER DEFAULT 0,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 转接请求表
CREATE TABLE handover_requests (
    id INTEGER PRIMARY KEY,
    request_id VARCHAR(50) UNIQUE,
    user_id VARCHAR(100),
    conversation_id VARCHAR(100),
    trigger_reason VARCHAR(50),
    priority INTEGER,
    status VARCHAR(20),
    user_message TEXT,
    ai_response TEXT,
    context_data TEXT, -- JSON格式
    assigned_agent_id INTEGER REFERENCES agents(id),
    estimated_wait_time INTEGER,
    queue_position INTEGER,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    resolved_at TIMESTAMP
);

-- 会话记录表
CREATE TABLE handover_sessions (
    id INTEGER PRIMARY KEY,
    request_id VARCHAR(50) REFERENCES handover_requests(request_id),
    agent_id INTEGER REFERENCES agents(id),
    session_start TIMESTAMP,
    session_end TIMESTAMP,
    message_count INTEGER,
    satisfaction_rating FLOAT,
    resolution_summary TEXT
);

-- 操作日志表
CREATE TABLE handover_logs (
    id INTEGER PRIMARY KEY,
    request_id VARCHAR(50),
    action VARCHAR(50),
    operator_id INTEGER REFERENCES users(id),
    details TEXT,
    created_at TIMESTAMP
);
```

### 2.3 API接口设计

#### 2.3.1 转接请求API
- `POST /api/handover/request` - 创建转接请求
- `GET /api/handover/requests` - 获取转接请求列表
- `GET /api/handover/request/{id}` - 获取单个转接请求详情
- `PUT /api/handover/request/{id}` - 更新转接请求状态
- `DELETE /api/handover/request/{id}` - 取消转接请求

#### 2.3.2 客服管理API
- `GET /api/agents` - 获取客服人员列表
- `POST /api/agents` - 创建客服账户
- `PUT /api/agents/{id}/status` - 更新客服状态
- `GET /api/agents/{id}/workload` - 获取客服工作负载

#### 2.3.3 会话管理API
- `POST /api/sessions/takeover` - 接管会话
- `POST /api/sessions/{id}/message` - 发送消息
- `PUT /api/sessions/{id}/complete` - 完成会话
- `GET /api/sessions/{id}/history` - 获取会话历史

### 2.4 前端界面设计

#### 2.4.1 管理仪表板
- **实时统计**: 待处理请求数、在线客服数、平均响应时间
- **请求队列**: 按优先级和等待时间排序的请求列表
- **客服状态**: 所有客服的在线状态和工作负载

#### 2.4.2 转接请求管理
- **请求列表**: 支持筛选、排序、搜索的请求管理界面
- **请求详情**: 完整的用户信息、对话历史、处理记录
- **批量操作**: 批量分配、批量状态更新

#### 2.4.3 客服工作台
- **会话界面**: 类似即时通讯的对话界面
- **用户信息**: 用户资料、历史记录、标签管理
- **快捷回复**: 常用回复模板、知识库搜索

#### 2.4.4 质量监控
- **服务报表**: 响应时间、解决率、满意度统计
- **绩效分析**: 个人和团队绩效对比
- **趋势分析**: 历史数据趋势图表

### 2.5 安全性设计

#### 2.5.1 权限控制
- **角色定义**: 管理员、客服主管、客服人员
- **权限矩阵**: 不同角色对不同功能的访问权限
- **数据隔离**: 客服只能访问分配给自己的会话

#### 2.5.2 数据保护
- **敏感信息加密**: 用户隐私信息加密存储
- **访问日志**: 记录所有数据访问和操作行为
- **数据备份**: 定期备份重要业务数据

#### 2.5.3 操作审计
- **操作记录**: 所有关键操作的详细日志
- **异常监控**: 异常操作行为的实时告警
- **合规性**: 符合数据保护法规要求

## 3. 实施计划

### 3.1 第一阶段：数据模型和基础API
- 创建数据库模型
- 实现基础的CRUD API
- 集成到现有Flask应用

### 3.2 第二阶段：核心业务逻辑
- 实现转接请求处理流程
- 开发客服分配算法
- 集成Telegram机器人

### 3.3 第三阶段：管理界面
- 开发管理仪表板
- 实现转接请求管理界面
- 构建客服工作台

### 3.4 第四阶段：高级功能
- 添加质量监控功能
- 实现报表和分析
- 完善安全性和审计功能

## 4. 技术要点

### 4.1 实时通信
- 使用WebSocket实现实时消息推送
- 客服状态变更的实时通知
- 新请求的即时提醒

### 4.2 性能优化
- 数据库索引优化
- 缓存热点数据
- 异步处理耗时操作

### 4.3 扩展性
- 模块化设计，便于功能扩展
- 支持多租户架构
- 预留第三方系统集成接口

## 5. 风险评估

### 5.1 技术风险
- **数据迁移**: 现有数据的平滑迁移
- **性能影响**: 新功能对现有系统性能的影响
- **兼容性**: 与现有组件的兼容性问题

### 5.2 业务风险
- **用户体验**: 功能切换过程中的用户体验
- **服务中断**: 部署过程中可能的服务中断
- **培训成本**: 客服人员的培训和适应成本

### 5.3 缓解措施
- 分阶段部署，降低风险
- 充分测试，确保质量
- 制定回滚方案，应对突发情况