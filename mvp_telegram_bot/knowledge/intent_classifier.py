#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
意图识别分类器
基于关键词和模式的简单意图识别
"""

import re
from typing import Dict, List, Optional, Tuple
from enum import Enum

class IntentType(Enum):
    """意图类型枚举"""
    GREETING = "greeting"  # 问候
    PRODUCT_INFO = "product_info"  # 产品信息
    TECHNICAL_SUPPORT = "technical_support"  # 技术支持
    PRICING = "pricing"  # 价格咨询
    ORDER_STATUS = "order_status"  # 订单状态
    COMPLAINT = "complaint"  # 投诉建议
    CONTACT_INFO = "contact_info"  # 联系方式
    GENERAL_INQUIRY = "general_inquiry"  # 一般咨询
    UNKNOWN = "unknown"  # 未知意图

class IntentClassifier:
    """意图分类器"""
    
    def __init__(self):
        # 定义意图关键词模式
        self.intent_patterns = {
            IntentType.GREETING: {
                'keywords': ['你好', '您好', 'hello', 'hi', '早上好', '下午好', '晚上好', '问候'],
                'patterns': [r'^(你好|您好|hi|hello)', r'(早上好|下午好|晚上好)']
            },
            IntentType.PRODUCT_INFO: {
                'keywords': ['产品', '功能', '特性', '介绍', '详情', '规格', '参数', '配置', '型号'],
                'patterns': [r'(什么是|介绍.*产品|产品.*功能)', r'(有什么.*功能|支持.*功能)']
            },
            IntentType.TECHNICAL_SUPPORT: {
                'keywords': ['问题', '故障', '错误', '不能', '无法', '失败', '异常', 'bug', '修复', '解决'],
                'patterns': [r'(怎么.*解决|如何.*修复)', r'(出现.*问题|遇到.*错误)']
            },
            IntentType.PRICING: {
                'keywords': ['价格', '费用', '收费', '多少钱', '成本', '报价', '优惠', '折扣'],
                'patterns': [r'(多少钱|什么价格)', r'(收费.*标准|价格.*如何)']
            },
            IntentType.ORDER_STATUS: {
                'keywords': ['订单', '购买', '支付', '发货', '物流', '配送', '到货', '状态'],
                'patterns': [r'(订单.*状态|查询.*订单)', r'(什么时候.*发货|何时.*到货)']
            },
            IntentType.COMPLAINT: {
                'keywords': ['投诉', '建议', '意见', '反馈', '不满', '差评', '改进'],
                'patterns': [r'(我要.*投诉|提出.*建议)', r'(反馈.*问题|意见.*建议)']
            },
            IntentType.CONTACT_INFO: {
                'keywords': ['联系', '电话', '邮箱', '地址', '客服', '人工', '转接'],
                'patterns': [r'(联系.*方式|客服.*电话)', r'(转.*人工|人工.*客服)']
            }
        }
        
        # 问题类型权重
        self.intent_weights = {
            IntentType.GREETING: 1.2,
            IntentType.TECHNICAL_SUPPORT: 1.1,
            IntentType.PRODUCT_INFO: 1.0,
            IntentType.PRICING: 1.0,
            IntentType.ORDER_STATUS: 1.0,
            IntentType.COMPLAINT: 0.9,
            IntentType.CONTACT_INFO: 0.8
        }
    
    def preprocess_text(self, text: str) -> str:
        """预处理文本"""
        if not text:
            return ""
        
        # 转换为小写
        text = text.lower()
        
        # 移除多余空格
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def calculate_intent_score(self, text: str, intent_type: IntentType) -> float:
        """计算特定意图的匹配分数"""
        text = self.preprocess_text(text)
        
        if intent_type not in self.intent_patterns:
            return 0.0
        
        patterns = self.intent_patterns[intent_type]
        score = 0.0
        
        # 关键词匹配
        keyword_matches = 0
        for keyword in patterns['keywords']:
            if keyword in text:
                keyword_matches += 1
        
        if patterns['keywords']:
            keyword_score = keyword_matches / len(patterns['keywords'])
            score += keyword_score * 0.7  # 关键词权重70%
        
        # 模式匹配
        pattern_matches = 0
        for pattern in patterns.get('patterns', []):
            if re.search(pattern, text):
                pattern_matches += 1
        
        if patterns.get('patterns'):
            pattern_score = min(pattern_matches / len(patterns['patterns']), 1.0)
            score += pattern_score * 0.3  # 模式权重30%
        
        # 应用意图权重
        weight = self.intent_weights.get(intent_type, 1.0)
        score *= weight
        
        return min(score, 1.0)
    
    def classify_intent(self, text: str, threshold: float = 0.1) -> Tuple[IntentType, float]:
        """分类用户意图"""
        if not text:
            return IntentType.UNKNOWN, 0.0
        
        best_intent = IntentType.UNKNOWN
        best_score = 0.0
        
        # 计算每个意图的分数
        for intent_type in IntentType:
            if intent_type == IntentType.UNKNOWN:
                continue
                
            score = self.calculate_intent_score(text, intent_type)
            
            if score > best_score and score >= threshold:
                best_intent = intent_type
                best_score = score
        
        # 如果没有找到匹配的意图，归类为一般咨询
        if best_intent == IntentType.UNKNOWN and best_score < threshold:
            best_intent = IntentType.GENERAL_INQUIRY
            best_score = 0.05  # 给一个很低的分数
        
        return best_intent, best_score
    
    def get_intent_suggestions(self, intent_type: IntentType) -> List[str]:
        """根据意图类型获取建议的回复模板"""
        suggestions = {
            IntentType.GREETING: [
                "您好！很高兴为您服务，请问有什么可以帮助您的吗？",
                "欢迎咨询！我是AI客服，请告诉我您的问题。"
            ],
            IntentType.PRODUCT_INFO: [
                "我来为您介绍产品信息...",
                "关于产品功能，我为您详细说明..."
            ],
            IntentType.TECHNICAL_SUPPORT: [
                "我来帮您解决技术问题...",
                "请详细描述您遇到的问题，我会尽力协助您。"
            ],
            IntentType.PRICING: [
                "关于价格信息，我为您查询...",
                "我来为您介绍相关的价格和优惠信息..."
            ],
            IntentType.ORDER_STATUS: [
                "我来帮您查询订单状态...",
                "关于您的订单信息，请稍等我为您查询..."
            ],
            IntentType.COMPLAINT: [
                "非常感谢您的反馈，我会认真记录您的意见...",
                "我们重视每一位客户的建议，请详细说明..."
            ],
            IntentType.CONTACT_INFO: [
                "我来为您提供联系方式...",
                "如需人工客服，我可以为您转接..."
            ],
            IntentType.GENERAL_INQUIRY: [
                "我来为您查找相关信息...",
                "请稍等，我为您查询相关内容..."
            ]
        }
        
        return suggestions.get(intent_type, ["我会尽力为您解答..."])
    
    def enhance_search_keywords(self, text: str, intent_type: IntentType) -> List[str]:
        """根据意图类型增强搜索关键词"""
        base_keywords = text.split()
        
        # 根据意图类型添加相关关键词
        intent_keywords = {
            IntentType.PRODUCT_INFO: ['产品', '功能', '特性'],
            IntentType.TECHNICAL_SUPPORT: ['问题', '解决', '帮助'],
            IntentType.PRICING: ['价格', '费用', '收费'],
            IntentType.ORDER_STATUS: ['订单', '状态', '查询'],
            IntentType.COMPLAINT: ['反馈', '建议', '意见'],
            IntentType.CONTACT_INFO: ['联系', '客服', '电话']
        }
        
        enhanced_keywords = base_keywords.copy()
        if intent_type in intent_keywords:
            enhanced_keywords.extend(intent_keywords[intent_type])
        
        return list(set(enhanced_keywords))  # 去重