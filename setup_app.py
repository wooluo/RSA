#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA CTF工具集 - Mac应用程序打包配置
使用py2app将GUI应用打包为Mac .app应用程序
"""

import os
import sys
from setuptools import setup

# 应用信息
APP_NAME = "RSA CTF Tools"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "专为CTF比赛中RSA相关题目设计的强大工具集"
APP_AUTHOR = "RSA CTF Tools Team"

# 主应用文件
APP_MAIN = "app_launcher.py"

# 应用程序数据文件
DATA_FILES = [
    "README.md",
    "GUI_USAGE.md", 
    "GUI_DEMO.md",
    "rsa_ctf_tool.py",
    "rsa_attacks.py", 
    "rsa_gui.py",  # GUI主界面模块
    "factor_tool.py",
    "quick_rsa.py",
    "math_utils.py",  # 数学工具模块，替代gmpy2
    "examples.py",
    "key.pub",
    "flag.b64",
    # Logo和图标文件
    "Logo.png",
    "logo_banner.png",
    # 圆角图标文件
    "app_icon_rounded.icns",
    "logo_about_rounded.png",
    "logo_icon_rounded.png", 
    "logo_medium_rounded.png",
    "logo_large_rounded.png"
]

# 包含的包
PACKAGES = ["PyQt6", "Crypto", "rsa", "requests"]

# py2app配置选项
OPTIONS = {
    'argv_emulation': False,  # 禁用argv模拟，避免Carbon框架问题
    'prefer_ppc': False,
    'semi_standalone': False,
    'strip': False,  # 不剥离符号，避免动态库问题
    'plist': {
        'CFBundleName': APP_NAME,
        'CFBundleDisplayName': APP_NAME,
        'CFBundleGetInfoString': f"{APP_NAME} {APP_VERSION}",
        'CFBundleIdentifier': 'com.rsactftools.app',
        'CFBundleVersion': APP_VERSION,
        'CFBundleShortVersionString': APP_VERSION,
        'NSHumanReadableCopyright': f"Copyright © 2024 {APP_AUTHOR}. All rights reserved.",
        'NSHighResolutionCapable': True,
        'NSAppTransportSecurity': {
            'NSAllowsArbitraryLoads': True
        },
        'LSMinimumSystemVersion': '10.14.0',
        'CFBundleDocumentTypes': [
            {
                'CFBundleTypeName': 'RSA Public Key',
                'CFBundleTypeExtensions': ['pub', 'pem'],
                'CFBundleTypeRole': 'Viewer'
            },
            {
                'CFBundleTypeName': 'Encrypted File',
                'CFBundleTypeExtensions': ['b64', 'txt'],
                'CFBundleTypeRole': 'Viewer'
            }
        ]
    },
    'packages': PACKAGES,
    'includes': [
        'PyQt6.QtCore',
        'PyQt6.QtGui', 
        'PyQt6.QtWidgets',
        'Crypto.PublicKey.RSA',
        'Crypto.Util.number',
        'math_utils',  # 自定义数学工具模块
        'rsa',
        'requests',
        'base64',
        'json',
        'datetime',
        'pathlib',
        'traceback',
        'ctypes',
        'ctypes.util'
    ],
    'dylib_excludes': [],  # 不排除任何动态库
    'frameworks': [],  # 包含框架
    'excludes': [
        'tkinter',
        'matplotlib',
        'numpy',
        'scipy',
        'pandas'
    ],
    'resources': DATA_FILES,
    'iconfile': 'app_icon_rounded.icns',  # 使用圆角图标
    'optimize': 0,  # 不优化，避免gmpy2问题
    'compressed': False,  # 不压缩，避免动态库加载问题
    'site_packages': True,
    'arch': 'arm64',  # 明确指定架构
    'no_strip': True,  # 不剥离符号表
}

# 检查py2app是否安装
try:
    import py2app
except ImportError:
    print("❌ 错误: 需要安装py2app来构建Mac应用程序")
    print("请运行: pip install py2app")
    sys.exit(1)

# 检查主文件是否存在
if not os.path.exists(APP_MAIN):
    print(f"❌ 错误: 找不到主应用文件 {APP_MAIN}")
    sys.exit(1)

# 检查数据文件
missing_files = []
for file in DATA_FILES:
    if not os.path.exists(file):
        missing_files.append(file)

if missing_files:
    print("⚠️ 警告: 以下文件不存在，将从打包中排除:")
    for file in missing_files:
        print(f"   - {file}")
    DATA_FILES = [f for f in DATA_FILES if f not in missing_files]

setup(
    name=APP_NAME,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    author=APP_AUTHOR,
    app=[APP_MAIN],
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
    install_requires=[
        'PyQt6>=6.5.0',
        'pycryptodome>=3.15.0',
        # 'gmpy2>=2.1.0',  # 可选依赖，使用math_utils替代
        'rsa>=4.7.2',
        'requests>=2.25.1'
    ]
)