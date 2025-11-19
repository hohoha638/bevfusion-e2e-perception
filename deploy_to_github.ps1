# BEVFusion E2E - 自动部署到GitHub脚本 (Windows PowerShell)

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  BEVFusion E2E - GitHub自动部署" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# 检查Git是否安装
try {
    $gitVersion = git --version
    Write-Host "✓ Git已安装: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ 错误: Git未安装" -ForegroundColor Red
    Write-Host "请先安装Git: https://git-scm.com/"
    exit 1
}

Write-Host ""

# 获取用户信息
$username = Read-Host "请输入你的GitHub用户名"
$reponame = Read-Host "请输入你的GitHub仓库名 (默认: bevfusion-e2e-perception)"
if ([string]::IsNullOrWhiteSpace($reponame)) {
    $reponame = "bevfusion-e2e-perception"
}

Write-Host ""
Write-Host "仓库信息:" -ForegroundColor Blue
Write-Host "  用户名: $username"
Write-Host "  仓库名: $reponame"
Write-Host "  URL: https://github.com/$username/$reponame"
Write-Host ""

$confirm = Read-Host "确认信息正确? (y/n)"
if ($confirm -ne "y" -and $confirm -ne "Y") {
    Write-Host "已取消" -ForegroundColor Yellow
    exit 0
}

# 步骤1: 检查是否已初始化
Write-Host ""
Write-Host "[1/6] 检查Git仓库..." -ForegroundColor Blue
if (Test-Path ".git") {
    Write-Host "⚠ Git仓库已存在" -ForegroundColor Yellow
} else {
    Write-Host "初始化Git仓库..."
    git init
    Write-Host "✓ Git仓库初始化完成" -ForegroundColor Green
}

# 步骤2: 配置Git
Write-Host ""
Write-Host "[2/6] 配置Git用户信息..." -ForegroundColor Blue
$git_username = Read-Host "请输入你的Git用户名 (提交显示名)"
$git_email = Read-Host "请输入你的Git邮箱"

git config user.name "$git_username"
git config user.email "$git_email"
Write-Host "✓ Git配置完成" -ForegroundColor Green

# 步骤3: 添加文件
Write-Host ""
Write-Host "[3/6] 添加文件到暂存区..." -ForegroundColor Blue
git add .
Write-Host "✓ 所有文件已添加" -ForegroundColor Green

# 步骤4: 提交
Write-Host ""
Write-Host "[4/6] 创建提交..." -ForegroundColor Blue
$commitMessage = @"
Initial commit: BEVFusion E2E Multi-Task Perception System

Features:
- ✅ Core algorithm implementation
- ✅ Multi-task visualization tools
- ✅ Distributed training/testing scripts
- ✅ Tracking loss and evaluation metrics
- ✅ Comprehensive documentation

Fixed Critical Issues:
- ✅ Added requirements.txt
- ✅ Added dist_train.sh and dist_test.sh
- ✅ Implemented tracking_loss.py
- ✅ Implemented tracking_metrics.py
"@

git commit -m $commitMessage
Write-Host "✓ 提交完成" -ForegroundColor Green

# 步骤5: 添加远程仓库
Write-Host ""
Write-Host "[5/6] 配置远程仓库..." -ForegroundColor Blue
Write-Host ""
Write-Host "请选择连接方式:"
Write-Host "  1) HTTPS (需要Personal Access Token)"
Write-Host "  2) SSH (需要SSH密钥)"
Write-Host ""
$connection_type = Read-Host "选择 (1/2)"

if ($connection_type -eq "1") {
    $remote_url = "https://github.com/$username/$reponame.git"
} else {
    $remote_url = "git@github.com:$username/$reponame.git"
}

# 检查remote是否已存在
try {
    git remote get-url origin 2>$null
    Write-Host "⚠ remote 'origin' 已存在，更新URL..." -ForegroundColor Yellow
    git remote set-url origin $remote_url
} catch {
    git remote add origin $remote_url
}

Write-Host "✓ 远程仓库配置完成" -ForegroundColor Green
Write-Host "  URL: $remote_url"

# 步骤6: 推送
Write-Host ""
Write-Host "[6/6] 推送到GitHub..." -ForegroundColor Blue
Write-Host ""

if ($connection_type -eq "1") {
    Write-Host "提示: 密码处请输入Personal Access Token，而非GitHub密码" -ForegroundColor Yellow
    Write-Host "获取Token: https://github.com/settings/tokens"
    Write-Host ""
}

# 获取当前分支名
$current_branch = git rev-parse --abbrev-ref HEAD
Write-Host "推送分支: $current_branch"
Write-Host ""

try {
    git push -u origin $current_branch
    Write-Host ""
    Write-Host "==========================================" -ForegroundColor Green
    Write-Host "✓ 部署成功！" -ForegroundColor Green
    Write-Host "==========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "仓库地址:"
    Write-Host "  https://github.com/$username/$reponame"
    Write-Host ""
    Write-Host "下一步:"
    Write-Host "  1. 访问仓库查看文件"
    Write-Host "  2. 添加README描述"
    Write-Host "  3. 配置仓库设置"
    Write-Host ""
} catch {
    Write-Host ""
    Write-Host "✗ 推送失败" -ForegroundColor Red
    Write-Host ""
    Write-Host "可能的原因:"
    Write-Host "  1. GitHub仓库不存在"
    Write-Host "  2. 认证失败（Token/SSH密钥）"
    Write-Host "  3. 网络连接问题"
    Write-Host ""
    Write-Host "请手动执行:"
    Write-Host "  git push -u origin $current_branch"
    exit 1
}

Write-Host ""
Write-Host "按任意键退出..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
