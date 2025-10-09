const { exec } = require('child_process');
const path = require('path');
const os = require('os');

// 项目根目录
const projectRoot = __dirname;

console.log('开始打开界面...');
console.log('项目路径:', projectRoot);

// 检查是否安装了依赖
const fs = require('fs');
const packageJsonPath = path.join(projectRoot, 'package.json');

if (fs.existsSync(packageJsonPath)) {
    console.log('检测到package.json，项目已初始化');
    
    // 启动开发服务器
    console.log('正在启动开发服务器...');
    const devServer = exec('npm run dev', {
        cwd: projectRoot,
        shell: os.platform() === 'win32' ? 'cmd.exe' : '/bin/bash'
    });
    
    devServer.stdout.on('data', (data) => {
        console.log(`服务器输出: ${data}`);
        // 检测服务器是否成功启动
        if (data.includes('ready on')) {
            console.log('开发服务器已成功启动!');
            console.log('请打开浏览器访问: http://localhost:3000');
        }
    });
    
    devServer.stderr.on('data', (data) => {
        console.error(`服务器错误: ${data}`);
        
        // 如果是因为缺少依赖导致的错误，提示安装依赖
        if (data.includes('missing script: dev') || data.includes('cannot find module')) {
            console.log('\n检测到可能缺少依赖或脚本配置不正确。');
            console.log('请先运行: npm install');
            console.log('然后再运行: npm run dev');
            devServer.kill();
        }
    });
    
    devServer.on('close', (code) => {
        console.log(`开发服务器已关闭，退出码: ${code}`);
    });
    
    // 提供优雅退出
    process.on('SIGINT', () => {
        console.log('正在关闭开发服务器...');
        devServer.kill();
        process.exit(0);
    });
} else {
    console.error('错误: 未找到package.json，项目可能未初始化');
    console.log('请确保在正确的项目目录下运行此脚本');
}