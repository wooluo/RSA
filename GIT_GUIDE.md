# Git使用指南

## 项目初始化

```bash
# 克隆项目
git clone <repository-url>
cd RSA

# 或者从现有目录初始化
git init
git remote add origin <repository-url>
```

## 日常开发流程

### 1. 开始开发前
```bash
# 获取最新代码
git pull origin main

# 创建功能分支
git checkout -b feature/new-attack-method
```

### 2. 开发过程中
```bash
# 查看状态
git status

# 添加文件
git add .
# 或者添加特定文件
git add quick_rsa.py

# 提交更改
git commit -m "feat: 添加新的RSA攻击方法"
```

### 3. 完成开发后
```bash
# 推送到远程分支
git push origin feature/new-attack-method

# 创建Pull Request
# (在GitHub/GitLab等平台上完成)
```

## 提交信息规范

使用约定式提交(Conventional Commits)格式：

```
<类型>[可选范围]: <描述>

[可选的正文]

[可选的脚注]
```

### 常用类型
- `feat`: 新功能
- `fix`: 修复bug  
- `docs`: 文档更新
- `style`: 代码格式化
- `refactor`: 重构代码
- `test`: 添加测试
- `chore`: 构建工具或辅助工具的变动

### 示例
```bash
git commit -m "feat: 添加Wiener攻击方法"
git commit -m "fix: 修复因数分解的内存泄漏问题"
git commit -m "docs: 更新README安装说明"
git commit -m "test: 添加小指数攻击的单元测试"
```

## 常用Git命令

### 查看信息
```bash
git status              # 查看工作区状态
git log --oneline       # 查看提交历史
git diff                # 查看未暂存的更改
git diff --cached       # 查看已暂存的更改
```

### 分支操作
```bash
git branch              # 列出本地分支
git branch -r           # 列出远程分支
git checkout main       # 切换到main分支
git checkout -b new-branch  # 创建并切换到新分支
git branch -d old-branch    # 删除分支
```

### 撤销操作
```bash
git checkout -- file.py    # 撤销工作区的更改
git reset HEAD file.py      # 取消暂存
git reset --hard HEAD~1     # 撤销最近一次提交
```

### 远程操作
```bash
git remote -v           # 查看远程仓库
git fetch origin        # 获取远程更新
git pull origin main    # 拉取并合并远程分支
git push origin main    # 推送到远程分支
```

## 协作规范

### 1. 分支策略
- `main`: 主分支，始终保持可发布状态
- `develop`: 开发分支，集成最新功能
- `feature/*`: 功能分支，开发新功能
- `hotfix/*`: 热修复分支，紧急修复

### 2. 代码审查
- 所有功能都应通过Pull Request合并
- 至少需要一个人审查代码
- 确保通过所有测试

### 3. 提交前检查
```bash
# 运行测试
python3 test_rsa.py

# 检查代码格式
black --check .
flake8 .

# 检查依赖
pip-audit
```

## 忽略文件说明

项目的`.gitignore`文件已配置忽略：

- **Python相关**: `__pycache__/`, `*.pyc`, `venv/`, `dist/`, `*.egg-info/`
- **系统文件**: `.DS_Store` (macOS), `Thumbs.db` (Windows), `*~` (Linux)
- **编辑器**: `.vscode/`, `.idea/`, `*.sublime-*`
- **安全文件**: `*.pem`, `*.key`, `config.ini`, `*.secret`
- **临时文件**: `*.log`, `*.tmp`, `*.bak`

## 故障排除

### 问题1: 文件被意外提交
```bash
# 从版本控制中移除但保留本地文件
git rm --cached unwanted-file.txt

# 添加到.gitignore
echo "unwanted-file.txt" >> .gitignore
git add .gitignore
git commit -m "chore: 添加忽略文件"
```

### 问题2: 合并冲突
```bash
# 手动解决冲突后
git add .
git commit -m "resolve: 解决合并冲突"
```

### 问题3: 重置到特定提交
```bash
# 查看提交历史
git log --oneline

# 重置到特定提交(危险操作!)
git reset --hard <commit-hash>
```

## 最佳实践

1. **频繁提交**: 小步提交，便于追踪和回滚
2. **清晰描述**: 提交信息要清楚说明做了什么
3. **测试先行**: 提交前确保代码能正常运行
4. **保持同步**: 定期pull最新代码
5. **分支隔离**: 不同功能使用不同分支开发