import { NextRequest, NextResponse } from 'next/server'
import { writeFile, mkdir } from 'fs/promises'
import { existsSync } from 'fs'
import path from 'path'
// @ts-ignore
import pdf from 'pdf-parse'
// @ts-ignore
import mammoth from 'mammoth'

// 支持的文件类型处理器
const processFile = async (file: File): Promise<string> => {
  const buffer = Buffer.from(await file.arrayBuffer())
  
  try {
    // 根据文件类型处理内容
    if (file.type === 'text/plain' || file.type === 'text/markdown') {
      return buffer.toString('utf-8')
    }
    
    if (file.type === 'application/pdf') {
      // 使用pdf-parse解析PDF文件
      const data = await pdf(buffer)
      return data.text || `PDF文件: ${file.name}\n无法提取文本内容`
    }
    
    if (file.type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') {
      // 使用mammoth解析Word文档
      const result = await mammoth.extractRawText({ buffer })
      return result.value || `Word文档: ${file.name}\n无法提取文本内容`
    }
    
    if (file.type === 'application/msword') {
      // 老版本Word文档处理
      return `Word文档: ${file.name}\n注意: 老版本Word文档(.doc)需要特殊处理，建议转换为.docx格式`
    }
    
    if (file.type.includes('image/')) {
      return `图片文件: ${file.name}\n类型: ${file.type}\n大小: ${file.size} bytes\n注意: 图片内容需要OCR技术提取文字`
    }
    
    // 默认处理
    return `文件: ${file.name}\n类型: ${file.type}\n大小: ${file.size} bytes\n内容: ${buffer.toString('utf-8').substring(0, 1000)}...`
    
  } catch (error) {
    console.error(`处理文件 ${file.name} 时出错:`, error)
    return `文件: ${file.name}\n处理错误: ${error instanceof Error ? error.message : '未知错误'}\n原始大小: ${file.size} bytes`
  }
}

// 将内容转换为知识库JSON格式
const convertToKnowledgeBase = (filename: string, content: string) => {
  const timestamp = new Date().toISOString()
  const id = `kb_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
  
  return {
    id,
    title: filename.replace(/\.[^/.]+$/, ''), // 移除文件扩展名
    filename,
    content,
    type: 'document',
    created_at: timestamp,
    updated_at: timestamp,
    tags: [],
    category: 'uploaded',
    metadata: {
      source: 'file_upload',
      original_filename: filename
    }
  }
}

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData()
    const files = formData.getAll('files') as File[]
    
    if (!files || files.length === 0) {
      return NextResponse.json(
        { error: '没有找到上传的文件' },
        { status: 400 }
      )
    }

    const results = []
    // 直接保存到主知识库目录，让机器人能直接读取
    const knowledgeBaseDir = path.join('E:', 'AI客服', 'json_knowledge_base')
    
    // 确保知识库目录存在
    if (!existsSync(knowledgeBaseDir)) {
      await mkdir(knowledgeBaseDir, { recursive: true })
    }

    for (const file of files) {
      try {
        // 处理文件内容
        const content = await processFile(file)
        
        // 转换为知识库格式
        const knowledgeItem = convertToKnowledgeBase(file.name, content)
        
        // 保存为JSON文件
        const jsonFilename = `${knowledgeItem.id}.json`
        const jsonPath = path.join(knowledgeBaseDir, jsonFilename)
        
        await writeFile(jsonPath, JSON.stringify(knowledgeItem, null, 2), 'utf-8')
        
        results.push({
          success: true,
          filename: file.name,
          knowledgeId: knowledgeItem.id,
          jsonFile: jsonFilename,
          size: file.size,
          type: file.type
        })
        
      } catch (error) {
        console.error(`处理文件 ${file.name} 时出错:`, error)
        results.push({
          success: false,
          filename: file.name,
          error: `处理失败: ${error instanceof Error ? error.message : '未知错误'}`
        })
      }
    }

    return NextResponse.json({
      message: '文件处理完成',
      results,
      knowledgeBaseDir
    })
    
  } catch (error) {
    console.error('上传处理错误:', error)
    return NextResponse.json(
      { error: '服务器处理错误' },
      { status: 500 }
    )
  }
}

export async function GET() {
  return NextResponse.json({
    message: '知识库上传API',
    supportedTypes: [
      'text/plain',
      'text/markdown',
      'application/pdf',
      'application/msword',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
      'image/jpeg',
      'image/png',
      'image/jpg'
    ]
  })
}