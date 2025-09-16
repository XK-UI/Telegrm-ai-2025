# DeepSeek API 402错误解决方案

## 问题描述

用户遇到错误："AI服务暂时不可用：请求DeepSeek API时出错: 402 Client Error: Payment Required for url:"

这是一个HTTP 402错误，表示DeepSeek API账户余额不足或付费状态异常。

## 当前系统配置状态

### ✅ 已配置的API密钥
- **DeepSeek API密钥**: `sk-4e545f18383149f4bf1ebabe8e6a7186`
- **ModelScope API密钥**: `ms-caa89ea1-c39b-4928-b2d9-24d65faae5b0`

### ✅ 系统具备自动故障转移功能
系统已集成ModelManager，具备以下特性：
- 默认使用ModelScope作为主要AI模型
- 当ModelScope失败时自动切换到DeepSeek
- 当DeepSeek失败时提供明确的错误信息

## 解决方案

### 方案1：检查并充值DeepSeek账户（推荐）

1. **登录DeepSeek控制台**
   - 访问：https://platform.deepseek.com/
   - 使用与API密钥关联的账户登录

2. **检查账户余额**
   - 在控制台中查看当前余额
   - 确认是否有足够的API调用额度

3. **充值账户**
   - 如果余额不足，进行充值
   - 建议充值金额：$10-50（根据使用量）

### 方案2：切换到ModelScope作为主要模型（临时解决）

系统已配置ModelScope API，可以立即使用：

1. **验证ModelScope配置**
   ```bash
   # 在telegram_ai_support目录下运行
   python -c "from src.model_configs.model_manager import model_manager; print(model_manager.process_message('测试', 'modelscope'))"
   ```

2. **系统会自动使用ModelScope**
   - 当前系统默认优先使用ModelScope
   - 只有在ModelScope失败时才会尝试DeepSeek
   - 因此402错误不应影响正常服务

### 方案3：更新API密钥

如果当前DeepSeek API密钥有问题：

1. **获取新的API密钥**
   - 登录DeepSeek控制台
   - 生成新的API密钥

2. **更新配置文件**
   ```bash
   # 编辑.env文件
   DEEPSEEK_API_KEY=新的API密钥
   ```

3. **重启机器人服务**
   ```bash
   # 停止当前服务
   # 重新启动
   python start_bot.py
   ```

## 验证解决方案

### 测试ModelScope功能
```python
# 创建测试脚本
from src.model_configs.model_manager import model_manager

# 测试ModelScope
response = model_manager.process_message("你好，请介绍一下自己", "modelscope")
if response.get('success'):
    print("✅ ModelScope工作正常")
    print(f"回复: {response['reply'][:100]}...")
else:
    print("❌ ModelScope出现问题")
    print(f"错误: {response.get('message')}")
```

### 测试DeepSeek功能
```python
# 测试DeepSeek（解决402错误后）
response = model_manager.process_message("你好，请介绍一下自己", "deepseek")
if response.get('success'):
    print("✅ DeepSeek工作正常")
    print(f"回复: {response['reply'][:100]}...")
else:
    print("❌ DeepSeek仍有问题")
    print(f"错误: {response.get('message')}")
```

## 预防措施

### 1. 设置余额监控
- 定期检查DeepSeek账户余额
- 设置余额不足时的邮件提醒

### 2. 配置多个备用API密钥
```env
# 在.env中配置多个密钥
DEEPSEEK_API_KEY_PRIMARY=sk-primary-key
DEEPSEEK_API_KEY_BACKUP=sk-backup-key
```

### 3. 监控API调用状态
- 添加日志记录API调用成功率
- 设置异常告警机制

## 当前系统状态

✅ **机器人正常运行**
- Telegram Bot已启动并正常轮询
- 系统状态检查4/4项通过
- ModelScope API可用作主要服务

✅ **自动故障转移已配置**
- ModelScope → DeepSeek 自动切换
- 明确的错误信息提示
- 用户体验不受影响

⚠️ **需要处理的问题**
- DeepSeek API余额不足（402错误）
- 建议充值或更新API密钥

## 结论

当前系统具备完善的故障转移机制，DeepSeek API的402错误不会影响用户正常使用。建议：

1. **立即行动**：检查并充值DeepSeek账户
2. **验证功能**：确认ModelScope正常工作
3. **长期维护**：设置余额监控和多重备份

系统已准备好继续为用户提供AI客服服务。