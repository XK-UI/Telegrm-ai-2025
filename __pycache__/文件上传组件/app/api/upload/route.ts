import { type NextRequest, NextResponse } from "next/server"

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData()
    const file = formData.get("file") as File

    if (!file) {
      return NextResponse.json({ success: false, message: "没有文件上传" }, { status: 400 })
    }

    await new Promise((resolve) => setTimeout(resolve, 1000))

    // For demo purposes, we'll just return a mock response
    const mockUrl = `/uploads/${Date.now()}-${file.name}`

    return NextResponse.json({
      success: true,
      url: mockUrl,
      fileName: file.name,
      fileSize: file.size,
      fileType: file.type,
    })
  } catch (error) {
    console.error("Upload error:", error)
    return NextResponse.json({ success: false, message: "服务器错误" }, { status: 500 })
  }
}
