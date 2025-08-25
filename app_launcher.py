#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA CTF工具集 - Mac应用程序启动器
确保在.app包中正确加载所有模块和资源
"""

import sys
import os
from pathlib import Path

def setup_app_environment():
    """设置应用程序环境"""
    # 获取应用程序包路径
    if getattr(sys, 'frozen', False):
        # 运行在打包后的.app中
        app_dir = Path(sys.executable).parent
        resources_dir = app_dir / '../Resources'
    else:
        # 开发模式
        app_dir = Path(__file__).parent
        resources_dir = app_dir
    
    # 添加资源目录到Python路径
    if resources_dir.exists():
        sys.path.insert(0, str(resources_dir))
    
    # 设置工作目录
    os.chdir(str(app_dir))
    
    return resources_dir

def check_dependencies():
    """检查依赖是否可用"""
    missing_deps = []
    
    # 检查PyQt6
    try:
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import Qt
        from PyQt6.QtGui import QFont
    except ImportError as e:
        missing_deps.append(f"PyQt6: {e}")
    
    # 检查密码学库
    try:
        import gmpy2
    except ImportError as e:
        missing_deps.append(f"gmpy2: {e}")
    
    try:
        import rsa
    except ImportError as e:
        missing_deps.append(f"rsa: {e}")
    
    try:
        from Crypto.Util.number import long_to_bytes
    except ImportError as e:
        missing_deps.append(f"pycryptodome: {e}")
    
    try:
        import requests
    except ImportError as e:
        missing_deps.append(f"requests: {e}")
    
    return missing_deps

def check_modules():
    """检查RSA工具模块"""
    missing_modules = []
    
    try:
        from rsa_ctf_tool import RSACTFTool
    except ImportError as e:
        missing_modules.append(f"rsa_ctf_tool: {e}")
    
    try:
        from rsa_attacks import RSAAttacks
    except ImportError as e:
        missing_modules.append(f"rsa_attacks: {e}")
    
    try:
        from factor_tool import FactorTool
    except ImportError as e:
        missing_modules.append(f"factor_tool: {e}")
    
    return missing_modules

def show_error_dialog(title, message):
    """显示错误对话框"""
    try:
        from PyQt6.QtWidgets import QApplication, QMessageBox
        import sys
        
        app = QApplication(sys.argv)
        
        msg_box = QMessageBox()
        msg_box.setIcon(QMessageBox.Icon.Critical)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setDetailedText(f"Python路径: {sys.path}\n工作目录: {os.getcwd()}")
        msg_box.exec()
        
    except Exception:
        # 如果PyQt6不可用，使用系统对话框
        import subprocess
        subprocess.run([
            'osascript', '-e',
            f'display dialog "{message}" with title "{title}" buttons {{"OK"}} default button "OK" with icon caution'
        ])

def main():
    """主启动函数"""
    try:
        # 设置应用环境
        resources_dir = setup_app_environment()
        
        # 检查依赖
        missing_deps = check_dependencies()
        if missing_deps:
            error_msg = "缺少以下依赖库:\n" + "\n".join(missing_deps)
            error_msg += "\n\n请确保所有依赖都已正确打包。"
            show_error_dialog("依赖错误", error_msg)
            return 1
        
        # 检查模块
        missing_modules = check_modules()
        if missing_modules:
            error_msg = "缺少以下RSA工具模块:\n" + "\n".join(missing_modules)
            error_msg += "\n\n请确保所有Python文件都已包含在应用包中。"
            show_error_dialog("模块错误", error_msg)
            return 1
        
        # 启动GUI应用
        from rsa_gui import main as gui_main
        gui_main()
        return 0
        
    except Exception as e:
        error_msg = f"启动应用程序时发生错误:\n{str(e)}"
        show_error_dialog("启动错误", error_msg)
        return 1

if __name__ == '__main__':
    sys.exit(main())