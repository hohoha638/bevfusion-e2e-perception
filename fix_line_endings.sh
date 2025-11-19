#!/bin/bash
# 修复换行符问题的脚本

echo "=========================================="
echo "  修复Git换行符警告"
echo "=========================================="
echo ""

# 配置Git换行符处理
echo "正在配置Git..."

# 核心配置：禁用自动转换
git config core.autocrlf false

# 在检出时不转换，在提交时转换为LF
git config core.eol lf

# 警告换行符不一致
git config core.safecrlf warn

echo "✓ Git配置完成"
echo ""

# 刷新所有文件（应用.gitattributes）
echo "刷新文件以应用换行符规则..."
git add --renormalize .

echo "✓ 完成"
echo ""
echo "配置信息:"
git config --get core.autocrlf
git config --get core.eol
git config --get core.safecrlf

echo ""
echo "建议:"
echo "1. 提交更改: git commit -m 'chore: Normalize line endings'"
echo "2. 推送到远程: git push"
echo ""
