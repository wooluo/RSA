# RSA CTF工具集 - Mac应用程序构建指南

## 📋 概述

本指南将帮助您将RSA CTF工具集打包为独立的Mac应用程序(.app)，方便在macOS系统上分发和使用。

## 🔧 环境要求

### 系统要求
- **操作系统**: macOS 10.14 (Mojave) 或更高版本
- **Python**: 3.7 或更高版本
- **Xcode命令行工具**: 用于编译某些依赖

### Python依赖
- `py2app`: Mac应用程序打包工具
- `PyQt6`: GUI框架
- `pycryptodome`: 密码学库
- `gmpy2`: 大数运算库
- `rsa`: RSA算法库
- `requests`: HTTP请求库

## 🚀 快速开始

### 方法1: 使用Python构建脚本（推荐）

```bash
# 1. 确保在项目目录中
cd /path/to/RSA

# 2. 激活虚拟环境（如果使用）
source venv/bin/activate

# 3. 运行构建脚本
python3 build_app.py
```

### 方法2: 使用Bash脚本

```bash
# 1. 给脚本执行权限
chmod +x build_app.sh

# 2. 运行构建脚本
./build_app.sh
```

### 方法3: 手动构建

```bash
# 1. 安装py2app
pip install py2app

# 2. 清理之前的构建
rm -rf build/ dist/

# 3. 构建开发版本（快速，用于测试）
python3 setup_app.py py2app -A

# 4. 构建发布版本（完整，用于分发）
python3 setup_app.py py2app
```

## 📁 文件结构

构建相关的文件：

```
RSA/
├── setup_app.py          # py2app配置文件
├── app_launcher.py       # 应用启动器
├── build_app.py          # Python构建脚本
├── build_app.sh          # Bash构建脚本
├── create_icon.py        # 图标生成脚本
├── app_icon.icns         # 应用图标（可选）
└── BUILD_MAC_APP.md      # 本文档
```

## 🎨 自定义图标

### 自动生成图标
```bash
python3 create_icon.py
```

### 手动创建图标
1. 创建1024x1024像素的PNG图标
2. 使用以下命令转换为ICNS格式：

```bash
# 创建iconset目录
mkdir app_icon.iconset

# 生成不同尺寸（手动或使用图像编辑软件）
# 复制到iconset目录中，命名格式如下：
# icon_16x16.png, icon_16x16@2x.png
# icon_32x32.png, icon_32x32@2x.png
# ... 等等

# 转换为ICNS
iconutil -c icns app_icon.iconset
```

## 🔨 构建选项

### 开发模式 (-A 参数)
- **优点**: 构建快速，适合测试
- **缺点**: 依赖原始Python文件，不能独立分发
- **用途**: 开发和调试阶段

```bash
python3 setup_app.py py2app -A
```

### 发布模式（默认）
- **优点**: 完全独立，可以分发给其他用户
- **缺点**: 构建时间长，应用体积大
- **用途**: 最终发布版本

```bash
python3 setup_app.py py2app
```

## 📦 分发格式

### .app应用包
- 位置: `dist/RSA CTF Tools.app`
- 用法: 直接双击运行，或拖拽到Applications文件夹

### DMG磁盘映像
```bash
# 手动创建DMG
hdiutil create -volname "RSA CTF Tools" -srcfolder "dist/RSA CTF Tools.app" -ov -format UDZO RSA_CTF_Tools_v1.0.0.dmg
```

## 🛠️ 故障排除

### 常见问题

#### 1. py2app安装失败
```bash
# 确保有Xcode命令行工具
xcode-select --install

# 升级pip和setuptools
pip install --upgrade pip setuptools

# 重新安装py2app
pip install py2app
```

#### 2. gmpy2编译失败
```bash
# 安装必要的库
brew install gmp mpfr libmpc

# 重新安装gmpy2
pip install gmpy2
```

#### 3. 应用启动失败
- 检查终端输出的错误信息
- 确保所有依赖都已正确打包
- 尝试重新构建发布版本

#### 4. Gatekeeper警告
首次运行时，macOS可能会阻止应用：
1. 右键点击应用，选择"打开"
2. 在系统偏好设置 > 安全与隐私中允许
3. 或者在终端中运行：
   ```bash
   xattr -cr "dist/RSA CTF Tools.app"
   ```

### 调试技巧

#### 1. 查看构建日志
```bash
python3 setup_app.py py2app --verbose
```

#### 2. 测试依赖
```bash
# 在Python中测试导入
python3 -c "import PyQt6, gmpy2, rsa, Crypto; print('所有依赖正常')"
```

#### 3. 检查应用内容
```bash
# 查看应用包内容
open "dist/RSA CTF Tools.app/Contents"

# 检查Python路径
ls "dist/RSA CTF Tools.app/Contents/Resources"
```

## ⚙️ 高级配置

### 自定义setup_app.py

可以修改`setup_app.py`中的以下选项：

- `APP_NAME`: 应用名称
- `APP_VERSION`: 版本号
- `CFBundleIdentifier`: 应用标识符
- `packages`: 包含的Python包
- `includes`: 强制包含的模块
- `excludes`: 排除的模块

### 优化应用大小

1. **排除不必要的模块**:
   ```python
   'excludes': [
       'tkinter', 'matplotlib', 'numpy', 'scipy', 'pandas'
   ]
   ```

2. **使用系统Python（不推荐）**:
   ```python
   'semi_standalone': True
   ```

3. **压缩资源**:
   ```python
   'compressed': True
   ```

## 📋 检查清单

构建前确保：
- [ ] 所有Python依赖已安装
- [ ] RSA工具模块都在当前目录
- [ ] 虚拟环境已激活（如果使用）
- [ ] 有足够的磁盘空间（至少1GB）

构建后确保：
- [ ] 应用可以正常启动
- [ ] 所有功能模块都能正常工作
- [ ] 文件拖拽功能正常
- [ ] 网络功能正常（在线分解）

## 🎯 最佳实践

1. **使用虚拟环境**: 避免系统Python环境的干扰
2. **测试构建**: 先构建开发版本进行测试
3. **定期清理**: 删除build和dist目录重新构建
4. **版本控制**: 使用Git跟踪构建脚本的变化
5. **文档更新**: 构建新版本时更新版本号和说明

## 📞 技术支持

如果遇到构建问题：

1. 检查Python和依赖版本
2. 查看构建过程中的错误信息
3. 尝试在干净的虚拟环境中重新构建
4. 参考py2app官方文档
5. 检查macOS系统版本兼容性

## 🔗 相关资源

- [py2app官方文档](https://py2app.readthedocs.io/)
- [PyQt6文档](https://doc.qt.io/qtforpython/)
- [macOS应用分发指南](https://developer.apple.com/documentation/xcode/distributing_your_app_for_beta_testing_and_releases)

---

**🎉 祝您构建成功！享受使用独立的RSA CTF工具集Mac应用程序！**