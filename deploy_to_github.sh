#!/bin/bash
# BEVFusion E2E - 自动部署到GitHub脚本 (Linux/Mac)

set -e

echo "=========================================="
echo "  BEVFusion E2E - GitHub自动部署"
echo "=========================================="
echo ""

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 检查Git是否安装
if ! command -v git &> /dev/null; then
    echo -e "${RED}错误: Git未安装${NC}"
    echo "请先安装Git: https://git-scm.com/"
    exit 1
fi

echo -e "${GREEN}✓ Git已安装: $(git --version)${NC}"
echo ""

# 获取用户信息
read -p "请输入你的GitHub用户名: " username
read -p "请输入你的GitHub仓库名 (默认: bevfusion-e2e-perception): " reponame
reponame=${reponame:-bevfusion-e2e-perception}

echo ""
echo -e "${BLUE}仓库信息:${NC}"
echo "  用户名: $username"
echo "  仓库名: $reponame"
echo "  URL: https://github.com/$username/$reponame"
echo ""

read -p "确认信息正确? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "已取消"
    exit 1
fi

# 步骤1: 检查是否已初始化
echo ""
echo -e "${BLUE}[1/6] 检查Git仓库...${NC}"
if [ -d ".git" ]; then
    echo -e "${YELLOW}⚠ Git仓库已存在${NC}"
else
    echo "初始化Git仓库..."
    git init
    echo -e "${GREEN}✓ Git仓库初始化完成${NC}"
fi

# 步骤2: 配置Git
echo ""
echo -e "${BLUE}[2/6] 配置Git用户信息...${NC}"
read -p "请输入你的Git用户名 (提交显示名): " git_username
read -p "请输入你的Git邮箱: " git_email

git config user.name "$git_username"
git config user.email "$git_email"
echo -e "${GREEN}✓ Git配置完成${NC}"

# 步骤3: 添加文件
echo ""
echo -e "${BLUE}[3/6] 添加文件到暂存区...${NC}"
git add .
echo -e "${GREEN}✓ 所有文件已添加${NC}"

# 步骤4: 提交
echo ""
echo -e "${BLUE}[4/6] 创建提交...${NC}"
git commit -m "Initial commit: BEVFusion E2E Multi-Task Perception System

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
"
echo -e "${GREEN}✓ 提交完成${NC}"

# 步骤5: 添加远程仓库
echo ""
echo -e "${BLUE}[5/6] 配置远程仓库...${NC}"
echo ""
echo "请选择连接方式:"
echo "  1) HTTPS (需要Personal Access Token)"
echo "  2) SSH (需要SSH密钥)"
echo ""
read -p "选择 (1/2): " connection_type

if [ "$connection_type" == "1" ]; then
    remote_url="https://github.com/$username/$reponame.git"
else
    remote_url="git@github.com:$username/$reponame.git"
fi

# 检查remote是否已存在
if git remote get-url origin &> /dev/null; then
    echo -e "${YELLOW}⚠ remote 'origin' 已存在，更新URL...${NC}"
    git remote set-url origin "$remote_url"
else
    git remote add origin "$remote_url"
fi

echo -e "${GREEN}✓ 远程仓库配置完成${NC}"
echo "  URL: $remote_url"

# 步骤6: 推送
echo ""
echo -e "${BLUE}[6/6] 推送到GitHub...${NC}"
echo ""

if [ "$connection_type" == "1" ]; then
    echo -e "${YELLOW}提示: 密码处请输入Personal Access Token，而非GitHub密码${NC}"
    echo "获取Token: https://github.com/settings/tokens"
    echo ""
fi

# 获取当前分支名
current_branch=$(git rev-parse --abbrev-ref HEAD)
echo "推送分支: $current_branch"
echo ""

if git push -u origin "$current_branch"; then
    echo ""
    echo "=========================================="
    echo -e "${GREEN}✓ 部署成功！${NC}"
    echo "=========================================="
    echo ""
    echo "仓库地址:"
    echo "  https://github.com/$username/$reponame"
    echo ""
    echo "下一步:"
    echo "  1. 访问仓库查看文件"
    echo "  2. 添加README描述"
    echo "  3. 配置仓库设置"
    echo ""
else
    echo ""
    echo -e "${RED}✗ 推送失败${NC}"
    echo ""
    echo "可能的原因:"
    echo "  1. GitHub仓库不存在"
    echo "  2. 认证失败（Token/SSH密钥）"
    echo "  3. 网络连接问题"
    echo ""
    echo "请手动执行:"
    echo "  git push -u origin $current_branch"
    exit 1
fi
