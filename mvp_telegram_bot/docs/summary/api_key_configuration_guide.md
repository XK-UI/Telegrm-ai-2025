# API密钥配置指南

## 问题描述

机器人启动时出现LLM API认证失败错误：
```
API请求失败: 401 - {"error":{"message":"Authentication Fails, Your api key: ****_key is invalid","type":"authentication_error","param":null,"code":"invalid_request_error"}}
```

## 问题原因

`.env`文件中的`DEEPSEEK_API_KEY`配置为无效的测试密钥`test_key`，导致API认证失败。

## 解决方案

### 1. 获取有效的DeepSeek API密钥

1. 访问 [DeepSeek官网](https://platform.deepseek.com/)
2. 注册账号并登录
3. 进入API管理页面
4. 创建新的API密钥
5. 复制生成的密钥（格式通常为：`sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`）

### 2. 配置API密钥

编辑项目根目录下的`.env`文件：

```bash
# 将下面的占位符替换为真实的API密钥
DEEPSEEK_API_KEY=sk-your_actual_deepseek_api_key_here
```

### 3. 重启机器人

保存配置后重启机器人服务：

```bash
python main.py
```

## 验证配置

正确配置后，机器人启动日志应显示：
- ✅ API连接正常
- 不再出现认证失败警告

## 注意事项

1. **安全性**：请勿将真实API密钥提交到版本控制系统
2. **密钥格式**：DeepSeek API密钥通常以`sk-`开头
3. **配额管理**：注意API调用配额和费用
4. **备用方案**：API失败时机器人会自动使用知识库原文回复

## 故障排除

如果配置后仍有问题：

1. 检查密钥是否完整复制（无多余空格）
2. 确认API密钥未过期
3. 验证账户余额是否充足
4. 检查网络连接是否正常

---

**修复时间**: 2025-09-15 20:52
**影响范围**: LLM API认证和智能回复功能
**修复状态**: 配置已更新，需要用户提供有效API密钥