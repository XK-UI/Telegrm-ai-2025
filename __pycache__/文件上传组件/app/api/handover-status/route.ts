import { NextRequest, NextResponse } from 'next/server'
import fs from 'fs'
import path from 'path'

// 对话状态管理器数据文件路径
const CONVERSATION_STATES_PATH = path.join(process.cwd(), '..', '..', 'conversation_states.json')

interface ConversationState {
  user_id: string
  chat_id: string
  state: 'active' | 'pending_handover' | 'human_service' | 'timeout' | 'completed'
  ai_service_active: boolean
  consecutive_no_match_count: number
  last_activity: string
  messages: Array<{
    role: 'user' | 'assistant'
    content: string
    timestamp: string
  }>
  handover_ticket?: {
    ticket_id: string
    reason: 'consecutive_no_match' | 'user_request' | 'sensitive_topic'
    priority: 'high' | 'medium' | 'normal'
    timestamp: string
    conversation_history: Array<{
      role: 'user' | 'assistant'
      content: string
      timestamp: string
    }>
  }
}

interface ConversationStatesData {
  conversations: Record<string, ConversationState>
  statistics: {
    total_conversations: number
    active: number
    pending_handover: number
    human_service: number
    timeout: number
    completed: number
  }
}

// 读取对话状态数据
function readConversationStates(): ConversationStatesData | null {
  try {
    if (fs.existsSync(CONVERSATION_STATES_PATH)) {
      const data = fs.readFileSync(CONVERSATION_STATES_PATH, 'utf-8')
      return JSON.parse(data)
    }
  } catch (error) {
    console.error('读取对话状态文件失败:', error)
  }
  return null
}

// 转换数据格式为前端需要的格式
function transformToHandoverTickets(data: ConversationStatesData) {
  const tickets = []
  
  for (const [chatId, conversation] of Object.entries(data.conversations)) {
    if (conversation.state === 'pending_handover' || conversation.state === 'human_service') {
      const ticket = {
        ticket_id: conversation.handover_ticket?.ticket_id || `TICKET_${Date.now()}_${chatId}`,
        user_id: conversation.user_id,
        chat_id: conversation.chat_id,
        reason: conversation.handover_ticket?.reason || 'user_request',
        priority: conversation.handover_ticket?.priority || 'normal',
        timestamp: conversation.handover_ticket?.timestamp || conversation.last_activity,
        consecutive_no_match_count: conversation.consecutive_no_match_count,
        status: conversation.state,
        conversation_history: conversation.handover_ticket?.conversation_history || conversation.messages.slice(-10),
        waiting_time: calculateWaitingTime(conversation.handover_ticket?.timestamp || conversation.last_activity)
      }
      tickets.push(ticket)
    }
  }
  
  return tickets
}

// 计算等待时间（秒）
function calculateWaitingTime(timestamp: string): number {
  const now = new Date()
  const ticketTime = new Date(timestamp)
  return Math.floor((now.getTime() - ticketTime.getTime()) / 1000)
}

// GET 请求 - 获取人工介入状态
export async function GET(request: NextRequest) {
  try {
    const data = readConversationStates()
    
    if (!data) {
      // 如果没有数据文件，返回模拟数据
      return NextResponse.json({
        success: true,
        data: {
          tickets: [],
          statistics: {
            total_conversations: 0,
            pending_handover: 0,
            human_service: 0,
            timeout: 0,
            completed: 0
          }
        }
      })
    }
    
    const tickets = transformToHandoverTickets(data)
    
    return NextResponse.json({
      success: true,
      data: {
        tickets,
        statistics: data.statistics
      }
    })
    
  } catch (error) {
    console.error('获取人工介入状态失败:', error)
    return NextResponse.json(
      { 
        success: false, 
        error: '获取数据失败',
        message: error instanceof Error ? error.message : '未知错误'
      },
      { status: 500 }
    )
  }
}

// POST 请求 - 更新工单状态
export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    const { action, ticket_id, chat_id } = body
    
    const data = readConversationStates()
    if (!data) {
      return NextResponse.json(
        { success: false, error: '无法读取对话状态数据' },
        { status: 500 }
      )
    }
    
    // 根据action更新状态
    if (action === 'accept' && chat_id) {
      if (data.conversations[chat_id]) {
        data.conversations[chat_id].state = 'human_service'
        data.conversations[chat_id].ai_service_active = false
      }
    } else if (action === 'complete' && chat_id) {
      if (data.conversations[chat_id]) {
        data.conversations[chat_id].state = 'completed'
        data.conversations[chat_id].ai_service_active = true
      }
    }
    
    // 重新计算统计信息
    const stats = {
      total_conversations: Object.keys(data.conversations).length,
      active: 0,
      pending_handover: 0,
      human_service: 0,
      timeout: 0,
      completed: 0
    }
    
    for (const conversation of Object.values(data.conversations)) {
      stats[conversation.state]++
    }
    
    data.statistics = stats
    
    // 写回文件
    try {
      fs.writeFileSync(CONVERSATION_STATES_PATH, JSON.stringify(data, null, 2))
    } catch (writeError) {
      console.error('写入对话状态文件失败:', writeError)
      return NextResponse.json(
        { success: false, error: '更新状态失败' },
        { status: 500 }
      )
    }
    
    return NextResponse.json({
      success: true,
      message: '状态更新成功'
    })
    
  } catch (error) {
    console.error('更新工单状态失败:', error)
    return NextResponse.json(
      { 
        success: false, 
        error: '更新失败',
        message: error instanceof Error ? error.message : '未知错误'
      },
      { status: 500 }
    )
  }
}