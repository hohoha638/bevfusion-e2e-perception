# BEVFusion 端到端多任务感知系统 - GitHub部署指南

> **完整的GitHub仓库部署流程**

---

## 📋 目录

1. [准备工作](#准备工作)
2. [初始化Git仓库](#初始化git仓库)
3. [创建GitHub仓库](#创建github仓库)
4. [提交代码](#提交代码)
5. [推送到GitHub](#推送到github)
6. [验证部署](#验证部署)
7. [后续更新](#后续更新)
8. [常见问题](#常见问题)

---

## 🚀 准备工作

### 1. 安装Git

**Windows:**
- 下载安装：https://git-scm.com/download/win
- 安装完成后，在命令行验证：`git --version`

**Linux/Mac:**
```bash
# Ubuntu/Debian
sudo apt-get install git

# Mac
brew install git

# 验证
git --version
```

### 2. 配置Git身份

```bash
# 设置用户名和邮箱（必须）
git config --global user.name "你的GitHub用户名"
git config --global user.email "你的GitHub邮箱"

# 验证配置
git config --global --list
```

### 3. 检查项目状态

在项目根目录执行：
```bash
cd e:\bev\becfusion\bevfusion-main

# 检查目录结构
dir  # Windows
ls -la  # Linux/Mac
```

---

## 📦 初始化Git仓库

### 步骤1: 初始化仓库

```bash
# 进入项目目录
cd e:\bev\becfusion\bevfusion-main

# 初始化Git仓库
git init

# 应该看到: Initialized empty Git repository in ...
```

### 步骤2: 检查.gitignore

```bash
# 查看.gitignore文件
cat .gitignore  # Linux/Mac
type .gitignore  # Windows

# ✅ 已更新，包含：
# - 模型文件 (*.pth, *.onnx)
# - 数据目录 (data/, output/)
# - 工作目录 (work_dirs/)
# - IDE配置 (.vscode/, .idea/)
```

### 步骤3: 检查文件状态

```bash
# 查看当前状态
git status

# 应该看到所有新文件（红色）
```

---

## 🌐 创建GitHub仓库

### 方法1: 通过Web界面创建

1. **登录GitHub**: https://github.com
2. **点击右上角 "+" → "New repository"**
3. **填写仓库信息**:
   - **Repository name**: `bevfusion-e2e-perception`
   - **Description**: `BEVFusion End-to-End Multi-Task Perception System`
   - **Public/Private**: 根据需要选择
   - **⚠️ 不要勾选**:
     - ❌ Add a README file
     - ❌ Add .gitignore
     - ❌ Choose a license
   
4. **点击 "Create repository"**

### 方法2: 通过GitHub CLI

```bash
# 安装GitHub CLI
# https://cli.github.com/

# 登录
gh auth login

# 创建仓库
gh repo create bevfusion-e2e-perception --public --description "BEVFusion End-to-End Multi-Task Perception System"
```

---

## 💾 提交代码

### 步骤1: 添加所有文件

```bash
# 添加所有文件到暂存区
git add .

# 查看暂存的文件
git status

# 应该看到所有文件变为绿色（已暂存）
```

### 步骤2: 创建初始提交

```bash
# 提交代码（重要：写一个有意义的commit message）
git commit -m "Initial commit: BEVFusion E2E Multi-Task Perception System

Features:
- ✅ Core algorithm implementation (BEV feature extractor, DETR head, multi-task head)
- ✅ Complete end-to-end fusion model
- ✅ Multi-task visualization tools
- ✅ Distributed training/testing scripts
- ✅ Tracking loss and evaluation metrics
- ✅ Comprehensive documentation

Fixed Critical Issues:
- ✅ Added requirements.txt
- ✅ Added dist_train.sh and dist_test.sh
- ✅ Implemented tracking_loss.py
- ✅ Implemented tracking_metrics.py

Documentation:
- README_E2E.md - System overview
- INSTALLATION_E2E.md - Installation guide
- DEPLOYMENT_E2E.md - Deployment guide
- ARCHITECTURE_GAPS_REPORT.md - Architecture analysis
- FIXES_APPLIED.md - Applied fixes
- SUMMARY.md - Summary report
"

# 应该看到：
# [main (root-commit) xxxxxxx] Initial commit: ...
# X files changed, XXXX insertions(+)
```

---

## 🚀 推送到GitHub

### 步骤1: 添加远程仓库

```bash
# 添加远程仓库（替换为你的GitHub用户名）
git remote add origin https://github.com/你的用户名/bevfusion-e2e-perception.git

# 验证远程仓库
git remote -v

# 应该看到：
# origin  https://github.com/你的用户名/bevfusion-e2e-perception.git (fetch)
# origin  https://github.com/你的用户名/bevfusion-e2e-perception.git (push)
```

### 步骤2: 推送代码

```bash
# 推送到GitHub（首次推送）
git push -u origin main

# 如果使用master分支
git push -u origin master

# 输入GitHub用户名和密码（或Personal Access Token）
```

### 步骤3: 使用Personal Access Token (推荐)

由于GitHub已不支持密码认证，需要使用Token：

1. **生成Token**:
   - 访问: https://github.com/settings/tokens
   - 点击 "Generate new token" → "Generate new token (classic)"
   - 选择权限: `repo` (完整控制)
   - 生成并复制Token

2. **使用Token推送**:
```bash
# 方式1: 在URL中包含Token（不推荐，会暴露）
git push https://TOKEN@github.com/你的用户名/bevfusion-e2e-perception.git main

# 方式2: 使用Git Credential Manager（推荐）
git push -u origin main
# 弹出窗口时输入Token而非密码

# 方式3: 使用SSH（最佳）
# 见下文"使用SSH"部分
```

---

## 🔐 使用SSH推送 (推荐)

### 步骤1: 生成SSH密钥

```bash
# 生成SSH密钥对
ssh-keygen -t ed25519 -C "你的GitHub邮箱"

# 按Enter使用默认位置
# 设置密码（可选）

# 查看公钥
cat ~/.ssh/id_ed25519.pub  # Linux/Mac
type %USERPROFILE%\.ssh\id_ed25519.pub  # Windows
```

### 步骤2: 添加SSH密钥到GitHub

1. 复制公钥内容
2. 访问: https://github.com/settings/ssh/new
3. Title: `BEVFusion Dev`
4. Key: 粘贴公钥内容
5. 点击 "Add SSH key"

### 步骤3: 更改远程仓库为SSH

```bash
# 查看当前远程仓库
git remote -v

# 更改为SSH URL
git remote set-url origin git@github.com:你的用户名/bevfusion-e2e-perception.git

# 验证
git remote -v

# 推送（无需密码）
git push -u origin main
```

---

## ✅ 验证部署

### 1. 检查GitHub仓库

访问你的仓库: `https://github.com/你的用户名/bevfusion-e2e-perception`

应该看到：
- ✅ 所有文件已上传
- ✅ README显示正常
- ✅ 提交历史显示

### 2. 检查关键文件

确认以下文件存在：
```
✅ README_E2E.md
✅ INSTALLATION_E2E.md
✅ DEPLOYMENT_E2E.md
✅ requirements.txt
✅ tools/dist_train.sh
✅ tools/dist_test.sh
✅ mmdet3d/models/losses/tracking_loss.py
✅ mmdet3d/core/evaluation/tracking_metrics.py
✅ ARCHITECTURE_GAPS_REPORT.md
✅ FIXES_APPLIED.md
✅ SUMMARY.md
```

### 3. 测试克隆

在另一个目录测试克隆：
```bash
cd /tmp  # 或其他目录
git clone https://github.com/你的用户名/bevfusion-e2e-perception.git
cd bevfusion-e2e-perception

# 验证文件完整性
ls -la
```

---

## 🔄 后续更新

### 场景1: 修改文件后提交

```bash
# 1. 查看修改
git status

# 2. 添加修改的文件
git add <文件名>
# 或添加所有修改
git add .

# 3. 提交
git commit -m "描述你的修改"

# 4. 推送
git push
```

### 场景2: 创建新分支开发

```bash
# 创建并切换到新分支
git checkout -b feature/new-feature

# 修改代码...
git add .
git commit -m "Add new feature"

# 推送新分支
git push -u origin feature/new-feature

# 在GitHub上创建Pull Request
```

### 场景3: 更新README

```bash
# 编辑README
nano README_E2E.md

# 提交
git add README_E2E.md
git commit -m "docs: Update README with new examples"
git push
```

---

## 📝 提交信息规范

使用语义化提交信息：

```bash
# 功能
git commit -m "feat: Add trajectory prediction module"

# 修复
git commit -m "fix: Resolve tracking loss NaN issue"

# 文档
git commit -m "docs: Update installation guide"

# 性能
git commit -m "perf: Optimize BEV feature extraction"

# 重构
git commit -m "refactor: Simplify multi-task head architecture"

# 测试
git commit -m "test: Add unit tests for tracking metrics"

# 样式
git commit -m "style: Format code with black"

# 构建
git commit -m "build: Update requirements.txt"
```

---

## 🎯 完整命令清单 (快速参考)

```bash
# ===== 初始化和首次推送 =====

# 1. 初始化
cd e:\bev\becfusion\bevfusion-main
git init

# 2. 配置
git config --global user.name "你的用户名"
git config --global user.email "你的邮箱"

# 3. 添加和提交
git add .
git commit -m "Initial commit: BEVFusion E2E Multi-Task Perception System"

# 4. 连接远程仓库
git remote add origin https://github.com/你的用户名/bevfusion-e2e-perception.git

# 5. 推送
git push -u origin main

# ===== 日常更新 =====

# 查看状态
git status

# 添加修改
git add .

# 提交
git commit -m "描述修改"

# 推送
git push

# ===== 拉取更新 =====

# 拉取远程更新
git pull

# 查看历史
git log --oneline

# 查看差异
git diff
```

---

## ❓ 常见问题

### Q1: 推送时要求输入密码但失败

**问题**: `remote: Support for password authentication was removed`

**解决**:
```bash
# 使用Personal Access Token
# 1. 生成Token: https://github.com/settings/tokens
# 2. 使用Token作为密码

# 或使用SSH
git remote set-url origin git@github.com:你的用户名/bevfusion-e2e-perception.git
```

### Q2: 文件太大无法推送

**问题**: `remote: error: File X is XXX MB; this exceeds GitHub's file size limit`

**解决**:
```bash
# 方案1: 添加到.gitignore
echo "大文件路径" >> .gitignore
git rm --cached 大文件路径
git commit -m "Remove large files"

# 方案2: 使用Git LFS
git lfs install
git lfs track "*.pth"
git add .gitattributes
```

### Q3: 已经提交了敏感信息

**问题**: 不小心提交了密码或Token

**解决**:
```bash
# ⚠️ 警告：这会重写历史
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch 敏感文件" \
  --prune-empty --tag-name-filter cat -- --all

# 强制推送
git push origin --force --all

# 然后在GitHub上撤销Token
```

### Q4: 冲突解决

**问题**: `CONFLICT (content): Merge conflict in file`

**解决**:
```bash
# 1. 查看冲突文件
git status

# 2. 手动编辑冲突文件，解决冲突标记：
# <<<<<<< HEAD
# =======
# >>>>>>> 

# 3. 标记为已解决
git add 冲突文件

# 4. 完成合并
git commit -m "Resolve merge conflict"
```

### Q5: 撤销提交

**问题**: 提交了错误的代码

**解决**:
```bash
# 方案1: 撤销最后一次提交（保留修改）
git reset --soft HEAD~1

# 方案2: 撤销最后一次提交（丢弃修改）
git reset --hard HEAD~1

# 方案3: 创建反向提交（推荐）
git revert HEAD
```

### Q6: 查看提交历史

```bash
# 简洁历史
git log --oneline

# 图形化历史
git log --graph --oneline --all

# 详细历史
git log -p

# 特定文件的历史
git log -- 文件路径
```

---

## 🎨 可选：美化仓库

### 1. 添加Badges

在README顶部添加：

```markdown
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-1.10+-red.svg)
![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)
![GitHub stars](https://img.shields.io/github/stars/你的用户名/bevfusion-e2e-perception)
```

### 2. 添加GitHub Actions (CI/CD)

创建 `.github/workflows/ci.yml`:

```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.8
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    - name: Run tests
      run: |
        python -m pytest tests/
```

### 3. 添加CONTRIBUTING.md

```bash
# 创建贡献指南
cat > CONTRIBUTING.md << 'EOF'
# Contributing to BEVFusion E2E

We welcome contributions! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a Pull Request

For more details, see [Development Guide](docs/DEVELOPMENT.md).
EOF

git add CONTRIBUTING.md
git commit -m "docs: Add contributing guidelines"
git push
```

---

## 📊 Git工作流程图

```
本地工作区          暂存区            本地仓库          远程仓库
─────────────      ─────────      ─────────────     ─────────────
   修改文件          git add          git commit         git push
      │                 │                 │                 │
      │                 │                 │                 │
      ▼                 ▼                 ▼                 ▼
   [files]    →    [staging]   →     [commits]    →    [GitHub]
      │                 │                 │                 │
      │                 │                 │                 │
      │◄────────────────┴─────────────────┴─────────────────┘
                         git pull / git clone
```

---

## 🎓 学习资源

- **Git官方文档**: https://git-scm.com/doc
- **GitHub文档**: https://docs.github.com
- **Pro Git电子书**: https://git-scm.com/book/zh/v2
- **交互式Git教程**: https://learngitbranching.js.org/

---

## ✅ 部署检查清单

完成后确认：

- [ ] Git已安装并配置
- [ ] GitHub仓库已创建
- [ ] 代码已提交到本地仓库
- [ ] 远程仓库已连接
- [ ] 代码已推送到GitHub
- [ ] GitHub上可以访问所有文件
- [ ] README显示正常
- [ ] .gitignore正确配置
- [ ] 敏感信息已移除
- [ ] 测试克隆成功

---

## 🎉 完成！

你的BEVFusion端到端多任务感知系统现已成功部署到GitHub！

**仓库地址**: `https://github.com/你的用户名/bevfusion-e2e-perception`

**下一步**:
1. 在GitHub上添加详细的项目描述
2. 设置GitHub Pages展示文档
3. 邀请团队成员协作
4. 开始接受Issues和Pull Requests

---

**最后更新**: 2024年11月19日  
**维护者**: BEVFusion Team  
**需要帮助?** 提交Issue: https://github.com/你的用户名/bevfusion-e2e-perception/issues
