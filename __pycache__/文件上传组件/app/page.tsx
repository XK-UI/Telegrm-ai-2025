"use client"

import { useState } from "react"
import { FileUpload } from "@/components/file-upload"
import { HandoverList } from "@/components/handover-list"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { 
  Bot, 
  Users, 
  Upload, 
  MessageCircle, 
  TrendingUp,
  Clock,
  CheckCircle
} from "lucide-react"

export default function Home() {
  const [activeTab, setActiveTab] = useState("dashboard")

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* 顶部导航栏 */}
      <div className="bg-white border-b border-gray-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
                <Bot className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">智能AI客服管理中心</h1>
                <p className="text-sm text-gray-600">让AI更懂人心，让服务更有温度</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Badge variant="outline" className="bg-green-50 text-green-700 border-green-200">
                <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
                AI服务运行中
              </Badge>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-6">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-3 mb-6">
            <TabsTrigger value="dashboard" className="flex items-center gap-2">
              <TrendingUp className="w-4 h-4" />
              服务概览
            </TabsTrigger>
            <TabsTrigger value="handover" className="flex items-center gap-2">
              <Users className="w-4 h-4" />
              人工介入
            </TabsTrigger>
            <TabsTrigger value="knowledge" className="flex items-center gap-2">
              <Upload className="w-4 h-4" />
              知识库管理
            </TabsTrigger>
          </TabsList>

          {/* 服务概览页面 */}
          <TabsContent value="dashboard" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <Card className="bg-gradient-to-r from-blue-500 to-blue-600 text-white hover:shadow-lg transition-shadow">
                <CardContent className="p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-blue-100 text-sm font-medium flex items-center">
                        <span className="mr-1">💬</span>
                        今日对话
                      </p>
                      <p className="text-2xl font-bold">1,247</p>
                      <p className="text-blue-100 text-xs mt-1">↑ 12% 较昨日 📈</p>
                    </div>
                    <MessageCircle className="w-8 h-8 text-blue-200" />
                  </div>
                </CardContent>
              </Card>
              
              <Card className="bg-gradient-to-r from-green-500 to-green-600 text-white hover:shadow-lg transition-shadow">
                <CardContent className="p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-green-100 text-sm font-medium flex items-center">
                        <span className="mr-1">🎯</span>
                        AI解决率
                      </p>
                      <p className="text-2xl font-bold">87.3%</p>
                      <p className="text-green-100 text-xs mt-1">↑ 3.2% 表现优秀 ✨</p>
                    </div>
                    <Bot className="w-8 h-8 text-green-200" />
                  </div>
                </CardContent>
              </Card>
              
              <Card className="bg-gradient-to-r from-orange-500 to-orange-600 text-white hover:shadow-lg transition-shadow">
                <CardContent className="p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-orange-100 text-sm font-medium flex items-center">
                        <span className="mr-1">⏳</span>
                        等待人工
                      </p>
                      <p className="text-2xl font-bold">3</p>
                      <p className="text-orange-100 text-xs mt-1">平均等待 2.5分钟 ⏰</p>
                    </div>
                    <Clock className="w-8 h-8 text-orange-200" />
                  </div>
                </CardContent>
              </Card>
              
              <Card className="bg-gradient-to-r from-purple-500 to-purple-600 text-white hover:shadow-lg transition-shadow">
                <CardContent className="p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-purple-100 text-sm font-medium flex items-center">
                        <span className="mr-1">💖</span>
                        满意度
                      </p>
                      <p className="text-2xl font-bold">4.8</p>
                      <p className="text-purple-100 text-xs mt-1">基于 156 条评价 😊</p>
                    </div>
                    <CheckCircle className="w-8 h-8 text-purple-200" />
                  </div>
                </CardContent>
              </Card>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <MessageCircle className="w-5 h-5 text-blue-500" />
                    <span className="mr-2">💬</span>
                    实时对话监控
                  </CardTitle>
                  <p className="text-sm text-gray-500 mt-1">小智正在为用户提供贴心服务</p>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between p-3 bg-green-50 rounded-lg border border-green-200">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center">
                          <span className="text-green-600 text-sm">😊</span>
                        </div>
                        <div>
                          <p className="text-sm font-medium flex items-center">
                            用户_001
                            <span className="ml-2 text-xs bg-green-100 text-green-600 px-2 py-1 rounded-full">活跃</span>
                          </p>
                          <p className="text-xs text-gray-600">"请问这个产品有什么特色功能？"</p>
                        </div>
                      </div>
                      <Badge className="bg-green-100 text-green-800">🤖 AI服务中</Badge>
                    </div>
                    <div className="flex items-center justify-between p-3 bg-blue-50 rounded-lg border border-blue-200">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                          <span className="text-blue-600 text-sm">🤔</span>
                        </div>
                        <div>
                          <p className="text-sm font-medium flex items-center">
                            用户_002
                            <span className="ml-2 text-xs bg-blue-100 text-blue-600 px-2 py-1 rounded-full">咨询中</span>
                          </p>
                          <p className="text-xs text-gray-600">"遇到了技术问题，能帮我看看吗？"</p>
                        </div>
                      </div>
                      <Badge className="bg-blue-100 text-blue-800">🔍 AI分析中</Badge>
                    </div>
                    <div className="flex items-center justify-between p-3 bg-orange-50 rounded-lg border border-orange-200">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 bg-orange-100 rounded-full flex items-center justify-center">
                          <span className="text-orange-600 text-sm">😅</span>
                        </div>
                        <div>
                          <p className="text-sm font-medium flex items-center">
                            用户_003
                            <span className="ml-2 text-xs bg-orange-100 text-orange-600 px-2 py-1 rounded-full">需要帮助</span>
                          </p>
                          <p className="text-xs text-gray-600">"这个问题比较复杂，能转人工吗？"</p>
                        </div>
                      </div>
                      <Badge className="bg-red-100 text-red-700">🚨 等待人工</Badge>
                    </div>
                    
                    <div className="mt-4 p-3 bg-gray-50 rounded-lg border border-gray-200">
                      <p className="text-sm text-gray-600 flex items-center">
                        <span className="mr-2">💡</span>
                        小智提示：当前有 1 位用户需要人工协助，请及时处理
                      </p>
                    </div>
                  </div>
                </CardContent>
              </Card>
              
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <TrendingUp className="w-5 h-5 text-purple-500" />
                    服务质量趋势
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-gray-600">AI回答准确率</span>
                      <div className="flex items-center gap-2">
                        <div className="w-24 h-2 bg-gray-200 rounded-full">
                          <div className="w-20 h-2 bg-green-500 rounded-full"></div>
                        </div>
                        <span className="text-sm font-medium">87%</span>
                      </div>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-gray-600">用户满意度</span>
                      <div className="flex items-center gap-2">
                        <div className="w-24 h-2 bg-gray-200 rounded-full">
                          <div className="w-22 h-2 bg-blue-500 rounded-full"></div>
                        </div>
                        <span className="text-sm font-medium">92%</span>
                      </div>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-gray-600">响应速度</span>
                      <div className="flex items-center gap-2">
                        <div className="w-24 h-2 bg-gray-200 rounded-full">
                          <div className="w-23 h-2 bg-purple-500 rounded-full"></div>
                        </div>
                        <span className="text-sm font-medium">95%</span>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* 人工介入页面 */}
          <TabsContent value="handover" className="space-y-6">
            <div className="text-center mb-6">
              <div className="flex items-center justify-center mb-4">
                <div className="w-12 h-12 bg-gradient-to-br from-orange-400 to-red-500 rounded-full flex items-center justify-center mr-3">
                  <span className="text-white text-lg">🤝</span>
                </div>
                <div>
                  <h2 className="text-xl font-bold text-gray-900">人工服务协助</h2>
                  <p className="text-sm text-gray-600">当我遇到困难时，会及时为您寻求人工帮助</p>
                </div>
              </div>
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 max-w-2xl mx-auto">
                <p className="text-blue-700 text-sm flex items-center justify-center">
                  <span className="mr-2">💡</span>
                  小智会在以下情况主动寻求人工协助：连续无法回答、用户主动请求、遇到敏感话题
                </p>
              </div>
            </div>
            <HandoverList />
          </TabsContent>

          {/* 知识库管理页面 */}
          <TabsContent value="knowledge" className="space-y-6">
            <div className="text-center mb-8">
              <div className="flex items-center justify-center mb-6">
                <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center mr-4">
                  <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-2">
                    小智知识库管理
                  </h2>
                  <div className="flex items-center justify-center text-sm text-green-600">
                    <div className="w-2 h-2 bg-green-500 rounded-full mr-2 animate-pulse"></div>
                    智能学习中
                  </div>
                </div>
              </div>
              <p className="text-lg text-gray-600 max-w-2xl mx-auto mb-4">
                📚 您好！请上传文档文件，我会认真学习每一份资料，
                让我的回答更加准确和贴心。
              </p>
              <div className="flex items-center justify-center space-x-6 text-sm text-gray-500">
                <div className="flex items-center">
                  <span className="text-blue-500 mr-1">📄</span>
                  支持多格式
                </div>
                <div className="flex items-center">
                  <span className="text-green-500 mr-1">🧠</span>
                  智能解析
                </div>
                <div className="flex items-center">
                  <span className="text-purple-500 mr-1">⚡</span>
                  快速学习
                </div>
                <div className="flex items-center">
                  <span className="text-orange-500 mr-1">🎯</span>
                  精准回答
                </div>
              </div>
            </div>

            <div className="bg-gradient-to-r from-blue-50 to-purple-50 border border-blue-200 rounded-lg p-6 mb-6">
              <div className="flex items-center justify-center mb-4">
                <span className="text-2xl mr-3">🤖</span>
                <div className="text-center">
                  <p className="text-blue-700 font-medium">小智正在等待学习新知识</p>
                  <p className="text-blue-600 text-sm">上传文档后，我会立即开始学习，让服务更贴心！</p>
                </div>
              </div>
            </div>
            
            <FileUpload
              acceptedFileTypes={[
                "text/plain",
                "text/markdown", 
                "application/pdf",
                "application/msword",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                "image/jpeg", 
                "image/png", 
                "image/jpg"
              ]}
              maxFileSize={100 * 1024 * 1024} // 100MB
              multiple={true}
              uploadUrl="/api/knowledge-upload"
              onFileListChange={(files) => {
                console.log("文件列表更新:", files)
              }}
              onUploadSuccess={(file) => {
                console.log("上传成功:", file)
              }}
              onUploadError={(file, error) => {
                console.log("上传失败:", file, error)
              }}
            />
            
            <div className="mt-6 bg-green-50 border border-green-200 rounded-lg p-4">
              <div className="flex items-center justify-center">
                <span className="text-green-600 mr-2">✨</span>
                <p className="text-green-700 text-sm">
                  小智提示：上传成功后，我会在几分钟内完成学习，然后就能为用户提供更专业的回答啦！
                </p>
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </main>
  )
}
