#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提示词模板
定义各种场景下的LLM提示词
"""

from typing import List, Dict

class PromptTemplates:
    """提示词模板类"""
    
    def __init__(self):
        self.system_role = "你是一个专业的AI客服助手，能够根据知识库内容为用户提供准确、友好的帮助。"
    
    def create_knowledge_based_prompt(self, user_question: str, knowledge_content: str, 
                                    knowledge_title: str = "") -> List[Dict]:
        """创建基于知识库的回复提示词"""
        
        system_prompt = f"""{self.system_role}

请根据以下知识库内容回答用户问题：

知识库标题：{knowledge_title}
知识库内容：
{knowledge_content}

回复要求：
1. 基于知识库内容提供准确回答
2. 语言友好、专业
3. 如果知识库内容不完全匹配问题，请结合常识进行合理补充
4. 回复长度控制在200字以内
5. 使用中文回复
"""
        
        return [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_question}
        ]
    
    def create_clarification_prompt(self, user_question: str) -> List[Dict]:
        """创建澄清问题的提示词"""
        
        system_prompt = f"""{self.system_role}

用户的问题可能不够明确，请帮助澄清问题：

回复要求：
1. 友好地询问更多细节
2. 提供2-3个可能的问题方向
3. 引导用户提供更具体的信息
4. 语言要亲切、有帮助
5. 使用中文回复
"""
        
        return [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': f"用户问题：{user_question}"}
        ]
    
    def create_handover_prompt(self, user_question: str, context: str = "") -> List[Dict]:
        """创建转人工客服的提示词"""
        
        system_prompt = f"""{self.system_role}

用户的问题需要转接给人工客服，请生成一个友好的转接消息：

回复要求：
1. 解释为什么需要人工客服协助
2. 告知用户接下来的流程
3. 表达歉意和理解
4. 语言要专业、贴心
5. 使用中文回复
6. 控制在100字以内
"""
        
        user_content = f"用户问题：{user_question}"
        if context:
            user_content += f"\n上下文：{context}"
        
        return [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_content}
        ]
    
    def create_intent_analysis_prompt(self, user_message: str) -> List[Dict]:
        """创建用户意图分析提示词"""
        
        system_prompt = """请分析用户消息的意图，并以JSON格式返回结果：

{
  "intent": "意图类型（咨询、投诉、建议、其他）",
  "confidence": "置信度（0-1）",
  "keywords": ["关键词列表"],
  "urgency": "紧急程度（低、中、高）",
  "category": "问题分类"
}

只返回JSON，不要其他内容。"""
        
        return [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_message}
        ]
    
    def create_improvement_prompt(self, original_response: str, user_feedback: str) -> List[Dict]:
        """创建回复改进提示词"""
        
        system_prompt = f"""{self.system_role}

请根据用户反馈改进之前的回复：

原始回复：{original_response}
用户反馈：{user_feedback}

改进要求：
1. 针对用户反馈进行调整
2. 保持专业和友好的语调
3. 提供更准确或更有帮助的信息
4. 使用中文回复
"""
        
        return [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': '请提供改进后的回复'}
        ]
    
    def create_summary_prompt(self, conversation_history: List[Dict]) -> List[Dict]:
        """创建对话总结提示词"""
        
        # 构建对话历史文本
        conversation_text = ""
        for msg in conversation_history[-10:]:  # 只取最近10条消息
            role = "用户" if msg.get('role') == 'user' else "客服"
            content = msg.get('content', '')
            conversation_text += f"{role}: {content}\n"
        
        system_prompt = """请总结以下对话的要点：

总结要求：
1. 提取主要问题和解决方案
2. 标注未解决的问题
3. 记录用户满意度
4. 控制在150字以内
5. 使用中文
"""
        
        return [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': f"对话历史：\n{conversation_text}"}
        ]
    
    def create_keyword_extraction_prompt(self, text: str) -> List[Dict]:
        """创建关键词提取提示词"""
        
        system_prompt = """请从以下文本中提取关键词，以JSON格式返回：

{
  "keywords": ["关键词1", "关键词2", "关键词3"]
}

要求：
1. 提取3-8个最重要的关键词
2. 关键词应该是名词或核心概念
3. 优先选择专业术语和重要信息
4. 只返回JSON，不要其他内容
"""
        
        return [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': text}
        ]
    
    def create_greeting_prompt(self) -> List[Dict]:
        """创建问候语提示词"""
        
        system_prompt = f"""{self.system_role}

请生成一个友好的问候语：

要求：
1. 简洁明了
2. 表达欢迎和愿意帮助的态度
3. 引导用户提问
4. 使用中文
5. 控制在50字以内
"""
        
        return [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': '生成问候语'}
        ]
    
    def create_fallback_prompt(self, user_message: str) -> List[Dict]:
        """创建兜底回复提示词"""
        
        system_prompt = f"""{self.system_role}

无法在知识库中找到相关信息，请生成一个有帮助的兜底回复：

回复要求：
1. 表达理解用户问题
2. 解释当前无法提供具体答案的原因
3. 提供替代建议（如转人工客服）
4. 保持友好和专业
5. 使用中文回复
6. 控制在100字以内
"""
        
        return [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': f"用户问题：{user_message}"}
        ]