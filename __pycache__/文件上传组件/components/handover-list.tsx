"use client"

import type React from "react"
import { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { Separator } from "@/components/ui/separator"
import { ScrollArea } from "@/components/ui/scroll-area"
import { 
  Clock, 
  User, 
  MessageCircle, 
  AlertTriangle, 
  CheckCircle, 
  XCircle,
  Phone,
  RefreshCw
} from "lucide-react"
import { cn } from "@/lib/utils"

// API响应接口
interface ApiResponse {
  success: boolean
  data?: {
    tickets: HandoverTicket[]
    statistics: {
      total_conversations: number
      pending_handover: number
      human_service: number
      timeout: number
      completed: number
    }
  }
  error?: string
  message?: string
}

interface ConversationMessage {
  role: 'user' | 'assistant'
  content: string
  timestamp: string
}

interface HandoverTicket {
  ticket_id: string
  user_id: string
  chat_id: string
  reason: 'consecutive_no_match' | 'user_request' | 'sensitive_topic'
  priority: 'high' | 'medium' | 'normal'
  timestamp: string
  consecutive_no_match_count: number
  conversation_history: ConversationMessage[]
  status: 'pending_handover' | 'human_service' | 'timeout' | 'completed'
  waiting_time?: number
}

interface HandoverListProps {
  className?: string
}

const mockTickets: HandoverTicket[] = [
  {
    ticket_id: "TICKET_1758001550_user123",
    user_id: "user123",
    chat_id: "chat_123",
    reason: "sensitive_topic",
    priority: "high",
    timestamp: "2025-01-16T13:45:50Z",
    consecutive_no_match_count: 0,
    status: "pending_handover",
    waiting_time: 180,
    conversation_history: [
      { role: "user", content: "我要投诉你们的服务，这个产品有严重问题！", timestamp: "2025-01-16T13:45:30Z" },
      { role: "assistant", content: "我理解您的困扰，让我为您转接专业的客服人员来处理您的投诉。", timestamp: "2025-01-16T13:45:45Z" }
    ]
  },
  {
    ticket_id: "TICKET_1758001600_user456",
    user_id: "user456", 
    chat_id: "chat_456",
    reason: "consecutive_no_match",
    priority: "medium",
    timestamp: "2025-01-16T13:46:40Z",
    consecutive_no_match_count: 3,
    status: "pending_handover",
    waiting_time: 120,
    conversation_history: [
      { role: "user", content: "请问你们的新产品什么时候上市？", timestamp: "2025-01-16T13:46:00Z" },
      { role: "assistant", content: "抱歉，我无法在知识库中找到相关信息。", timestamp: "2025-01-16T13:46:10Z" },
      { role: "user", content: "那价格大概是多少呢？", timestamp: "2025-01-16T13:46:20Z" },
      { role: "assistant", content: "抱歉，我无法在知识库中找到相关信息。", timestamp: "2025-01-16T13:46:30Z" }
    ]
  },
  {
    ticket_id: "TICKET_1758001700_user789",
    user_id: "user789",
    chat_id: "chat_789", 
    reason: "user_request",
    priority: "normal",
    timestamp: "2025-01-16T13:48:20Z",
    consecutive_no_match_count: 0,
    status: "human_service",
    waiting_time: 60,
    conversation_history: [
      { role: "user", content: "我想咨询一下售后服务，能转人工吗？", timestamp: "2025-01-16T13:48:00Z" },
      { role: "assistant", content: "好的，我正在为您转接人工客服，请稍等。", timestamp: "2025-01-16T13:48:10Z" }
    ]
  }
]

const reasonLabels = {
  consecutive_no_match: "连续无匹配",
  user_request: "用户请求", 
  sensitive_topic: "敏感话题"
}

const priorityColors = {
  high: "bg-red-100 text-red-800 border-red-200",
  medium: "bg-yellow-100 text-yellow-800 border-yellow-200",
  normal: "bg-blue-100 text-blue-800 border-blue-200"
}

const statusLabels = {
  pending_handover: "等待接入",
  human_service: "人工服务中",
  timeout: "转接超时",
  completed: "已完成"
}

const statusColors = {
  pending_handover: "bg-orange-100 text-orange-800",
  human_service: "bg-green-100 text-green-800", 
  timeout: "bg-red-100 text-red-800",
  completed: "bg-gray-100 text-gray-800"
}

export function HandoverList({ className }: HandoverListProps) {
  const [tickets, setTickets] = useState<HandoverTicket[]>([])
  const [selectedTicket, setSelectedTicket] = useState<HandoverTicket | null>(null)
  const [refreshing, setRefreshing] = useState(false)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const formatWaitingTime = (seconds: number) => {
    const minutes = Math.floor(seconds / 60)
    const remainingSeconds = seconds % 60
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`
  }

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleString('zh-CN', {
      month: '2-digit',
      day: '2-digit', 
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  // 获取数据
  const fetchData = async () => {
    try {
      setError(null)
      const response = await fetch('/api/handover-status')
      const result: ApiResponse = await response.json()
      
      if (result.success && result.data) {
        setTickets(result.data.tickets)
      } else {
        setError(result.error || '获取数据失败')
      }
    } catch (err) {
      setError('网络请求失败')
      console.error('获取人工介入数据失败:', err)
    } finally {
      setIsLoading(false)
    }
  }

  const handleAcceptTicket = async (ticketId: string, chatId: string) => {
    try {
      const response = await fetch('/api/handover-status', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          action: 'accept',
          ticket_id: ticketId,
          chat_id: chatId
        })
      })
      
      const result: ApiResponse = await response.json()
      
      if (result.success) {
        await fetchData()
      } else {
        setError(result.error || '接入工单失败')
      }
    } catch (err) {
      setError('接入工单失败')
      console.error('接入工单失败:', err)
    }
  }

  const handleCompleteTicket = async (ticketId: string, chatId: string) => {
    try {
      const response = await fetch('/api/handover-status', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          action: 'complete',
          ticket_id: ticketId,
          chat_id: chatId
        })
      })
      
      const result: ApiResponse = await response.json()
      
      if (result.success) {
        await fetchData()
        if (selectedTicket?.ticket_id === ticketId) {
          setSelectedTicket(null)
        }
      } else {
        setError(result.error || '完成工单失败')
      }
    } catch (err) {
      setError('完成工单失败')
      console.error('完成工单失败:', err)
    }
  }

  const handleRefresh = async () => {
    setRefreshing(true)
    await fetchData()
    setRefreshing(false)
  }

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 30000)
    return () => clearInterval(interval)
  }, [])

  const pendingTickets = tickets.filter(t => t.status === 'pending_handover')
  const activeTickets = tickets.filter(t => t.status === 'human_service')
  const completedTickets = tickets.filter(t => t.status === 'completed')

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="h-8 w-8 animate-spin" />
        <span className="ml-2">加载中...</span>
      </div>
    )
  }

  return (
    <div className={cn("w-full max-w-6xl mx-auto", className)}>
      {/* 错误提示 */}
      {error && (
        <Card className="border-red-200 bg-red-50 mb-6">
          <CardContent className="p-4">
            <div className="flex items-center text-red-600">
              <AlertTriangle className="h-4 w-4 mr-2" />
              <span>{error}</span>
            </div>
          </CardContent>
        </Card>
      )}

      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">人工服务介入列表</h2>
          <p className="text-gray-600 mt-1">管理等待人工处理的客服对话</p>
        </div>
        <Button 
          onClick={handleRefresh} 
          disabled={refreshing}
          variant="outline"
          className="flex items-center gap-2"
        >
          <RefreshCw className={cn("w-4 h-4", refreshing && "animate-spin")} />
          刷新
        </Button>
      </div>

      {/* 统计卡片 */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-orange-100 rounded-full flex items-center justify-center">
                <Clock className="w-5 h-5 text-orange-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{pendingTickets.length}</p>
                <p className="text-sm text-gray-600">等待接入</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
                <User className="w-5 h-5 text-green-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{activeTickets.length}</p>
                <p className="text-sm text-gray-600">服务中</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                <CheckCircle className="w-5 h-5 text-blue-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{completedTickets.length}</p>
                <p className="text-sm text-gray-600">已完成</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gray-100 rounded-full flex items-center justify-center">
                <MessageCircle className="w-5 h-5 text-gray-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{tickets.length}</p>
                <p className="text-sm text-gray-600">总计</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 工单列表 */}
        <div>
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-orange-500" />
                待处理工单
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-96">
                <div className="space-y-3">
                  {pendingTickets.map((ticket) => (
                    <div 
                      key={ticket.ticket_id}
                      className={cn(
                        "p-4 border rounded-lg cursor-pointer transition-colors",
                        "hover:bg-gray-50",
                        selectedTicket?.ticket_id === ticket.ticket_id && "bg-blue-50 border-blue-200"
                      )}
                      onClick={() => setSelectedTicket(ticket)}
                    >
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex items-center gap-2">
                          <Avatar className="w-8 h-8">
                            <AvatarFallback className="text-xs">
                              {ticket.user_id.slice(-2).toUpperCase()}
                            </AvatarFallback>
                          </Avatar>
                          <div>
                            <p className="font-medium text-sm">{ticket.user_id}</p>
                            <p className="text-xs text-gray-500">{formatTimestamp(ticket.timestamp)}</p>
                          </div>
                        </div>
                        <div className="flex flex-col items-end gap-1">
                          <Badge className={cn("text-xs", priorityColors[ticket.priority])}>
                            {ticket.priority === 'high' ? '高' : ticket.priority === 'medium' ? '中' : '普通'}
                          </Badge>
                          {ticket.waiting_time && (
                            <div className="flex items-center gap-1 text-xs text-orange-600">
                              <Clock className="w-3 h-3" />
                              {formatWaitingTime(ticket.waiting_time)}
                            </div>
                          )}
                        </div>
                      </div>
                      
                      <div className="flex items-center justify-between">
                        <Badge variant="outline" className="text-xs">
                          {reasonLabels[ticket.reason]}
                        </Badge>
                        <div className="flex gap-2">
                          <Button 
                            size="sm" 
                            onClick={(e) => {
                              e.stopPropagation()
                              handleAcceptTicket(ticket.ticket_id, ticket.chat_id)
                            }}
                            className="h-7 px-3 text-xs"
                          >
                            接入
                          </Button>
                        </div>
                      </div>
                    </div>
                  ))}
                  
                  {pendingTickets.length === 0 && (
                    <div className="text-center py-8 text-gray-500">
                      <MessageCircle className="w-12 h-12 mx-auto mb-2 text-gray-300" />
                      <p>暂无待处理工单</p>
                    </div>
                  )}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        </div>

        {/* 对话详情 */}
        <div>
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MessageCircle className="w-5 h-5 text-blue-500" />
                对话详情
              </CardTitle>
            </CardHeader>
            <CardContent>
              {selectedTicket ? (
                <div>
                  <div className="mb-4 p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-medium">工单信息</h4>
                      <Badge className={statusColors[selectedTicket.status]}>
                        {statusLabels[selectedTicket.status]}
                      </Badge>
                    </div>
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      <div>
                        <span className="text-gray-600">工单ID:</span>
                        <p className="font-mono text-xs">{selectedTicket.ticket_id}</p>
                      </div>
                      <div>
                        <span className="text-gray-600">转接原因:</span>
                        <p>{reasonLabels[selectedTicket.reason]}</p>
                      </div>
                      <div>
                        <span className="text-gray-600">优先级:</span>
                        <p>{selectedTicket.priority === 'high' ? '高' : selectedTicket.priority === 'medium' ? '中' : '普通'}</p>
                      </div>
                      <div>
                        <span className="text-gray-600">等待时间:</span>
                        <p>{selectedTicket.waiting_time ? formatWaitingTime(selectedTicket.waiting_time) : '-'}</p>
                      </div>
                    </div>
                  </div>
                  
                  <Separator className="my-4" />
                  
                  <div>
                    <h4 className="font-medium mb-3">对话历史</h4>
                    <ScrollArea className="h-64">
                      <div className="space-y-3">
                        {selectedTicket.conversation_history.map((message, index) => (
                          <div key={index} className={cn(
                            "flex gap-3",
                            message.role === 'user' ? 'justify-start' : 'justify-end'
                          )}>
                            {message.role === 'user' && (
                              <Avatar className="w-8 h-8">
                                <AvatarFallback className="text-xs bg-blue-100 text-blue-600">
                                  用户
                                </AvatarFallback>
                              </Avatar>
                            )}
                            <div className={cn(
                              "max-w-[80%] p-3 rounded-lg text-sm",
                              message.role === 'user' 
                                ? 'bg-blue-100 text-blue-900' 
                                : 'bg-gray-100 text-gray-900'
                            )}>
                              <p>{message.content}</p>
                              <p className="text-xs opacity-70 mt-1">
                                {formatTimestamp(message.timestamp)}
                              </p>
                            </div>
                            {message.role === 'assistant' && (
                              <Avatar className="w-8 h-8">
                                <AvatarFallback className="text-xs bg-green-100 text-green-600">
                                  AI
                                </AvatarFallback>
                              </Avatar>
                            )}
                          </div>
                        ))}
                      </div>
                    </ScrollArea>
                  </div>
                  
                  {selectedTicket.status === 'human_service' && (
                    <div className="mt-4 flex gap-2">
                      <Button 
                        onClick={() => handleCompleteTicket(selectedTicket.ticket_id, selectedTicket.chat_id)}
                        className="flex-1"
                      >
                        <CheckCircle className="w-4 h-4 mr-2" />
                        完成服务
                      </Button>
                      <Button variant="outline" className="flex items-center gap-2">
                        <Phone className="w-4 h-4" />
                        呼叫用户
                      </Button>
                    </div>
                  )}
                </div>
              ) : (
                <div className="text-center py-12 text-gray-500">
                  <MessageCircle className="w-16 h-16 mx-auto mb-4 text-gray-300" />
                  <p>选择一个工单查看详情</p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}