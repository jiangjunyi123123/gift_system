# 推送到 GitHub - 仓库 https://github.com/jiangjunyi123123/gift_system
# 请先安装 Git: https://git-scm.com/download/win

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "1. 初始化 Git（若未初始化）..." -ForegroundColor Cyan
if (-not (Test-Path ".git")) { git init } else { Write-Host "   已存在 .git，跳过" }

Write-Host "2. 添加所有文件到暂存区..." -ForegroundColor Cyan
git add .

Write-Host "3. 提交代码..." -ForegroundColor Cyan
git commit -m "初始提交"

Write-Host "4. 关联远程仓库..." -ForegroundColor Cyan
$remote = git remote get-url origin 2>$null
if (-not $remote) {
    git remote add origin https://github.com/jiangjunyi123123/gift_system.git
} else {
    Write-Host "   远程已存在: $remote"
}

Write-Host "5. 推送到 main 分支..." -ForegroundColor Cyan
git branch -M main
git push -u origin main

Write-Host "`n完成！" -ForegroundColor Green
