import os
import logging
import requests
import json
from datetime import datetime
from simple_kb_manager import SimpleKnowledgeBaseManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SimpleTelegramBot:
    """简化的Telegram机器人 - 不使用向量存储"""
    
    def __init__(self, token: str, kb_file: str = "unified_knowledge_base.json"):
        self.token = token
        self.base_url = f"https://api.telegram.org/bot{token}"
        self.kb_manager = SimpleKnowledgeBaseManager(kb_file)
        self.last_update_id = 0
        
        # 缓存机制
        self.query_cache = {}
        self.cache_max_size = 100
        
        logger.info(f"机器人初始化完成，知识库文件: {kb_file}")
        
    def get_updates(self, offset=None, timeout=30):
        """获取更新"""
        url = f"{self.base_url}/getUpdates"
        params = {
            'timeout': timeout,
            'offset': offset
        }
        
        try:
            response = requests.get(url, params=params, timeout=35)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"获取更新失败: {e}")
            return None
    
    def send_message(self, chat_id, text, reply_to_message_id=None):
        """发送消息"""
        url = f"{self.base_url}/sendMessage"
        data = {
            'chat_id': chat_id,
            'text': text,
            'parse_mode': 'Markdown'
        }
        
        if reply_to_message_id:
            data['reply_to_message_id'] = reply_to_message_id
        
        try:
            response = requests.post(url, json=data, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            return None
    
    def search_knowledge_base(self, query: str, use_cache: bool = True):
        """搜索知识库（带缓存）"""
        # 检查缓存
        if use_cache and query in self.query_cache:
            logger.info(f"从缓存获取结果: {query}")
            return self.query_cache[query]
        
        # 搜索知识库
        results = self.kb_manager.search(query, threshold=0.2, max_results=3)
        
        # 更新缓存
        if use_cache:
            if len(self.query_cache) >= self.cache_max_size:
                # 清理最旧的缓存项
                oldest_key = next(iter(self.query_cache))
                del self.query_cache[oldest_key]
            
            self.query_cache[query] = results
        
        return results
    
    def generate_response(self, user_message: str) -> str:
        """生成回复"""
        try:
            # 搜索知识库
            results = self.search_knowledge_base(user_message)
            
            if not results:
                return "抱歉，我没有找到相关信息。请联系人工客服获取帮助。\n\n输入 /help 查看可用命令。"
            
            # 使用最佳匹配结果
            best_match = results[0]
            similarity_score = best_match.get('similarity_score', 0)
            
            if similarity_score >= 0.5:
                # 高相似度，直接返回答案
                response = f"**{best_match['question']}**\n\n{best_match['answer']}"
                
                # 如果有多个相关结果，提供额外选项
                if len(results) > 1 and results[1].get('similarity_score', 0) >= 0.3:
                    response += "\n\n**相关问题:**\n"
                    for i, result in enumerate(results[1:3], 2):
                        response += f"{i}. {result['question']}\n"
                
                return response
            
            elif similarity_score >= 0.3:
                # 中等相似度，提供候选答案
                response = "我找到了一些可能相关的信息:\n\n"
                for i, result in enumerate(results[:2], 1):
                    response += f"**{i}. {result['question']}**\n{result['answer']}\n\n"
                
                response += "如果这些信息不能解决您的问题，请联系人工客服。"
                return response
            
            else:
                # 低相似度，建议联系人工客服
                return "抱歉，我没有找到完全匹配的信息。建议您:\n\n1. 尝试用不同的关键词重新提问\n2. 联系人工客服获取专业帮助\n\n输入 /help 查看可用命令。"
        
        except Exception as e:
            logger.error(f"生成回复时出错: {e}")
            return "系统暂时出现问题，请稍后再试或联系人工客服。"
    
    def handle_command(self, command: str, chat_id: int) -> str:
        """处理命令"""
        if command == '/start':
            return "欢迎使用AI客服系统！🤖\n\n我可以帮助您解答各种问题。请直接输入您的问题，我会尽力为您解答。\n\n输入 /help 查看更多命令。"
        
        elif command == '/help':
            return "**可用命令:**\n\n/start - 开始使用\n/help - 显示帮助\n/stats - 显示知识库统计\n/human - 转接人工客服\n\n**使用方法:**\n直接输入您的问题，我会在知识库中搜索相关答案。"
        
        elif command == '/stats':
            stats = self.kb_manager.get_statistics()
            return f"**知识库统计:**\n\n📚 总文档数: {stats['total_documents']}\n📂 分类数量: {len(stats['categories'])}\n🔄 最后更新: {stats.get('last_updated', '未知')[:10]}"
        
        elif command == '/human':
            return "正在为您转接人工客服...\n\n请稍等，客服人员会尽快与您联系。在等待期间，您也可以继续向我提问。"
        
        else:
            return "未知命令。输入 /help 查看可用命令。"
    
    def process_message(self, message):
        """处理消息"""
        try:
            chat_id = message['chat']['id']
            user_message = message.get('text', '')
            message_id = message['message_id']
            
            # 记录用户消息
            logger.info(f"收到消息 [Chat: {chat_id}]: {user_message}")
            
            # 处理命令
            if user_message.startswith('/'):
                response = self.handle_command(user_message, chat_id)
            else:
                # 处理普通消息
                response = self.generate_response(user_message)
            
            # 发送回复
            result = self.send_message(chat_id, response, reply_to_message_id=message_id)
            
            if result and result.get('ok'):
                logger.info(f"回复发送成功 [Chat: {chat_id}]")
            else:
                logger.error(f"回复发送失败 [Chat: {chat_id}]: {result}")
        
        except Exception as e:
            logger.error(f"处理消息时出错: {e}")
    
    def run(self):
        """运行机器人"""
        logger.info("机器人开始运行...")
        
        while True:
            try:
                # 获取更新
                updates = self.get_updates(offset=self.last_update_id + 1)
                
                if not updates or not updates.get('ok'):
                    continue
                
                # 处理每个更新
                for update in updates.get('result', []):
                    self.last_update_id = update['update_id']
                    
                    if 'message' in update:
                        self.process_message(update['message'])
            
            except KeyboardInterrupt:
                logger.info("机器人停止运行")
                break
            except Exception as e:
                logger.error(f"运行时出错: {e}")
                continue

def main():
    """主函数"""
    # 从环境变量获取Token
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        print("错误: 请设置环境变量 TELEGRAM_BOT_TOKEN")
        print("示例: set TELEGRAM_BOT_TOKEN=your_bot_token_here")
        return
    
    # 检查知识库文件
    kb_file = "unified_knowledge_base.json"
    if not os.path.exists(kb_file):
        print(f"错误: 知识库文件 {kb_file} 不存在")
        print("请先运行 migrate_knowledge_base.py 创建统一知识库")
        return
    
    # 创建并运行机器人
    bot = SimpleTelegramBot(token, kb_file)
    bot.run()

if __name__ == "__main__":
    main()