# GitHub快速部署 - 5分钟指南 ⚡

> 最快速度将项目部署到GitHub

---

## 🚀 方式1: 自动部署脚本（推荐）

### Windows用户

```powershell
# 右键 PowerShell 脚本 → "使用PowerShell运行"
.\deploy_to_github.ps1

# 或在PowerShell中执行
cd e:\bev\becfusion\bevfusion-main
powershell -ExecutionPolicy Bypass -File deploy_to_github.ps1
```

### Linux/Mac用户

```bash
# 添加执行权限
chmod +x deploy_to_github.sh

# 运行脚本
./deploy_to_github.sh
```

脚本会自动完成：
- ✅ 初始化Git仓库
- ✅ 配置用户信息
- ✅ 添加所有文件
- ✅ 创建提交
- ✅ 连接远程仓库
- ✅ 推送到GitHub

---

## 📋 方式2: 手动命令（10条命令）

### 第一步：创建GitHub仓库

访问 https://github.com/new

- Repository name: `bevfusion-e2e-perception`
- Description: `BEVFusion End-to-End Multi-Task Perception System`
- Public/Private: 根据需要选择
- ❌ **不要勾选任何选项**（README, .gitignore, License）

### 第二步：执行命令

```bash
# 1. 进入项目目录
cd e:\bev\becfusion\bevfusion-main

# 2. 初始化Git仓库
git init

# 3. 配置用户信息（首次使用Git需要）
git config --global user.name "你的GitHub用户名"
git config --global user.email "你的GitHub邮箱"

# 4. 添加所有文件
git add .

# 5. 创建提交
git commit -m "Initial commit: BEVFusion E2E Multi-Task Perception System"

# 6. 连接远程仓库（替换为你的用户名）
git remote add origin https://github.com/你的用户名/bevfusion-e2e-perception.git

# 7. 推送代码
git push -u origin main
```

---

## 🔐 认证方式

### 选项1: HTTPS + Personal Access Token (推荐新手)

1. **生成Token**:
   - 访问: https://github.com/settings/tokens
   - 点击 "Generate new token (classic)"
   - 勾选 `repo` 权限
   - 生成并**复制Token**

2. **推送时**:
   - Username: 你的GitHub用户名
   - Password: **粘贴Token（不是密码）**

### 选项2: SSH (推荐长期使用)

```bash
# 1. 生成SSH密钥
ssh-keygen -t ed25519 -C "你的邮箱"

# 2. 查看公钥
cat ~/.ssh/id_ed25519.pub  # Linux/Mac
type %USERPROFILE%\.ssh\id_ed25519.pub  # Windows

# 3. 复制公钥内容，添加到GitHub
# 访问: https://github.com/settings/ssh/new

# 4. 使用SSH URL
git remote set-url origin git@github.com:你的用户名/bevfusion-e2e-perception.git

# 5. 推送（无需密码）
git push -u origin main
```

---

## ✅ 验证部署

访问你的仓库: `https://github.com/你的用户名/bevfusion-e2e-perception`

应该看到：
- ✅ 所有文件已上传
- ✅ README正常显示
- ✅ 提交历史可见

---

## 🔄 后续更新

```bash
# 修改代码后...

# 1. 查看修改
git status

# 2. 添加修改
git add .

# 3. 提交
git commit -m "描述你的修改"

# 4. 推送
git push
```

---

## ❓ 常见错误

### 错误1: "remote: Support for password authentication was removed"

**原因**: GitHub不再支持密码认证

**解决**: 使用Personal Access Token或SSH

### 错误2: "fatal: remote origin already exists"

**原因**: remote已存在

**解决**: 
```bash
git remote set-url origin https://github.com/你的用户名/bevfusion-e2e-perception.git
```

### 错误3: "error: failed to push"

**原因**: 远程仓库有更新或不存在

**解决**:
```bash
# 如果仓库是空的
git push -u origin main --force

# 如果有更新
git pull origin main --allow-unrelated-histories
git push -u origin main
```

---

## 📞 需要帮助？

- **详细指南**: [GITHUB_DEPLOYMENT_GUIDE.md](GITHUB_DEPLOYMENT_GUIDE.md)
- **Git官方文档**: https://git-scm.com/doc
- **GitHub文档**: https://docs.github.com

---

## 🎯 核心命令速记

```bash
git init                    # 初始化
git add .                   # 添加文件
git commit -m "message"     # 提交
git remote add origin URL   # 连接远程
git push -u origin main     # 推送
```

---

**预计时间**: 5-10分钟  
**前置要求**: Git已安装，GitHub账号已注册  
**难度**: ⭐⭐☆☆☆
