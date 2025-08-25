#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA CTF工具集 - GUI界面
基于PyQt6的图形用户界面，集成所有RSA攻击和解密功能
"""

import sys
import os
import traceback
import base64
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QFileDialog, QMessageBox,
    QComboBox, QSpinBox, QGroupBox, QGridLayout, QProgressBar, QCheckBox,
    QSplitter, QFrame, QScrollArea, QFormLayout, QStatusBar, QMenuBar,
    QToolBar, QDialog, QDialogButtonBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QSettings, QRectF
from PyQt6.QtGui import QFont, QIcon, QPixmap, QAction, QTextCursor, QPainter, QPainterPath

# 导入我们的RSA工具模块
try:
    from rsa_ctf_tool import RSACTFTool
    from rsa_attacks import RSAAttacks
    from factor_tool import FactorTool
except ImportError as e:
    print(f"导入模块失败: {e}")
    print("请确保在正确的目录中运行，或者安装必要的依赖")


def create_rounded_pixmap(pixmap, radius=10):
    """创建圆角图片"""
    if pixmap.isNull():
        return pixmap
        
    # 创建一个新的透明图片
    rounded_pixmap = QPixmap(pixmap.size())
    rounded_pixmap.fill(Qt.GlobalColor.transparent)
    
    # 创建画家
    painter = QPainter(rounded_pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    
    # 创建圆角矩形路径
    path = QPainterPath()
    rect = QRectF(rounded_pixmap.rect())
    path.addRoundedRect(rect, radius, radius)
    
    # 裁剪并绘制原始图片
    painter.setClipPath(path)
    painter.drawPixmap(0, 0, pixmap)
    painter.end()
    
    return rounded_pixmap


def load_logo(logo_type="default"):
    """加载logo图片"""
    logo_files = {
        "default": "Logo.png",
        "banner": "logo_banner.png", 
        "about": "logo_about.png",
        "icon": "logo_icon.png",
        "medium": "logo_medium.png",
        "large": "logo_large.png"
    }
    
    logo_file = logo_files.get(logo_type, "Logo.png")
    logo_path = Path(__file__).parent / logo_file
    
    if logo_path.exists():
        return QPixmap(str(logo_path))
    
    # 如果优化后的logo不存在，尝试使用原始logo
    original_logo = Path(__file__).parent / "Logo.png"
    if original_logo.exists():
        return QPixmap(str(original_logo))
    
    return None


class WorkerThread(QThread):
    """工作线程，用于执行耗时的RSA操作"""
    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)

    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            result = self.func(*self.args, **self.kwargs)
            self.finished.emit(str(result))
        except Exception as e:
            self.error.emit(f"执行错误: {str(e)}\n{traceback.format_exc()}")


class QuickDecryptWidget(QWidget):
    """快速解密工具界面"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        title = QLabel("🚀 快速RSA解密工具")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 文件选择区域
        file_group = QGroupBox("文件选择")
        file_layout = QGridLayout(file_group)
        
        # 公钥文件
        file_layout.addWidget(QLabel("公钥文件:"), 0, 0)
        self.key_file_edit = QLineEdit()
        self.key_file_edit.setPlaceholderText("选择RSA公钥文件 (.pub, .pem)")
        file_layout.addWidget(self.key_file_edit, 0, 1)
        
        key_browse_btn = QPushButton("浏览...")
        key_browse_btn.clicked.connect(self.browse_key_file)
        file_layout.addWidget(key_browse_btn, 0, 2)
        
        # 密文文件
        file_layout.addWidget(QLabel("密文文件:"), 1, 0)
        self.cipher_file_edit = QLineEdit()
        self.cipher_file_edit.setPlaceholderText("选择密文文件 (.b64, .txt)")
        file_layout.addWidget(self.cipher_file_edit, 1, 1)
        
        cipher_browse_btn = QPushButton("浏览...")
        cipher_browse_btn.clicked.connect(self.browse_cipher_file)
        file_layout.addWidget(cipher_browse_btn, 1, 2)
        
        layout.addWidget(file_group)
        
        # 手动输入区域
        manual_group = QGroupBox("手动输入参数")
        manual_layout = QGridLayout(manual_group)
        
        manual_layout.addWidget(QLabel("RSA模数 n:"), 0, 0)
        self.n_edit = QLineEdit()
        self.n_edit.setPlaceholderText("可选：直接输入RSA模数n")
        manual_layout.addWidget(self.n_edit, 0, 1)
        
        manual_layout.addWidget(QLabel("公钥指数 e:"), 1, 0)
        self.e_edit = QLineEdit()
        self.e_edit.setPlaceholderText("可选：直接输入公钥指数e (默认65537)")
        manual_layout.addWidget(self.e_edit, 1, 1)
        
        manual_layout.addWidget(QLabel("质因数 p:"), 2, 0)
        self.p_edit = QLineEdit()
        self.p_edit.setPlaceholderText("可选：如果已知质因数p")
        manual_layout.addWidget(self.p_edit, 2, 1)
        
        manual_layout.addWidget(QLabel("质因数 q:"), 3, 0)
        self.q_edit = QLineEdit()
        self.q_edit.setPlaceholderText("可选：如果已知质因数q")
        manual_layout.addWidget(self.q_edit, 3, 1)
        
        layout.addWidget(manual_group)
        
        # 密文格式选择
        format_group = QGroupBox("密文格式")
        format_layout = QHBoxLayout(format_group)
        
        format_layout.addWidget(QLabel("密文格式:"))
        self.format_combo = QComboBox()
        self.format_combo.addItems(["base64", "hex", "int", "raw"])
        format_layout.addWidget(self.format_combo)
        format_layout.addStretch()
        
        layout.addWidget(format_group)
        
        # 控制按钮
        btn_layout = QHBoxLayout()
        
        self.decrypt_btn = QPushButton("🔓 开始解密")
        self.decrypt_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.decrypt_btn.clicked.connect(self.start_decrypt)
        btn_layout.addWidget(self.decrypt_btn)
        
        clear_btn = QPushButton("🗑️ 清空")
        clear_btn.clicked.connect(self.clear_all)
        btn_layout.addWidget(clear_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # 结果显示区域
        result_group = QGroupBox("解密结果")
        result_layout = QVBoxLayout(result_group)
        
        self.result_text = QTextEdit()
        self.result_text.setFont(QFont("Courier", 10))
        self.result_text.setPlaceholderText("解密结果将在这里显示...")
        result_layout.addWidget(self.result_text)
        
        layout.addWidget(result_group)
        
    def browse_key_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择RSA公钥文件", "", 
            "Public Key Files (*.pub *.pem *.key);;All Files (*)"
        )
        if file_path:
            self.key_file_edit.setText(file_path)
            
    def browse_cipher_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择密文文件", "", 
            "Cipher Files (*.b64 *.txt *.bin);;All Files (*)"
        )
        if file_path:
            self.cipher_file_edit.setText(file_path)
            
    def clear_all(self):
        """清空所有输入"""
        self.key_file_edit.clear()
        self.cipher_file_edit.clear()
        self.n_edit.clear()
        self.e_edit.clear()
        self.p_edit.clear()
        self.q_edit.clear()
        self.result_text.clear()
        
    def start_decrypt(self):
        """开始解密过程"""
        self.result_text.clear()
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # 不确定进度
        self.decrypt_btn.setEnabled(False)
        
        try:
            # 收集参数
            key_file = self.key_file_edit.text().strip()
            cipher_file = self.cipher_file_edit.text().strip()
            n = self.n_edit.text().strip()
            e = self.e_edit.text().strip()
            p = self.p_edit.text().strip()
            q = self.q_edit.text().strip()
            format_type = self.format_combo.currentText()
            
            # 验证输入
            if not key_file and not n:
                QMessageBox.warning(self, "参数错误", "请选择公钥文件或输入RSA模数n")
                self.progress_bar.setVisible(False)
                self.decrypt_btn.setEnabled(True)
                return
                
            if not cipher_file:
                QMessageBox.warning(self, "参数错误", "请选择密文文件")
                self.progress_bar.setVisible(False)
                self.decrypt_btn.setEnabled(True)
                return
            
            # 创建工作线程
            self.worker = WorkerThread(self.decrypt_worker, 
                                     key_file, cipher_file, n, e, p, q, format_type)
            self.worker.finished.connect(self.on_decrypt_finished)
            self.worker.error.connect(self.on_decrypt_error)
            self.worker.start()
            
        except Exception as e:
            self.on_decrypt_error(str(e))
            
    def decrypt_worker(self, key_file, cipher_file, n, e, p, q, format_type):
        """解密工作函数"""
        result = []
        
        try:
            # 创建RSA工具实例
            tool = RSACTFTool()
            
            # 加载公钥或设置参数
            if key_file and os.path.exists(key_file):
                result.append(f"📁 加载公钥文件: {key_file}")
                tool.load_public_key(key_file)
            elif n:
                result.append(f"⚙️ 使用手动输入的参数")
                n_int = int(n) if n else None
                e_int = int(e) if e else 65537
                p_int = int(p) if p else None
                q_int = int(q) if q else None
                tool.set_params(n_int, e_int, p=p_int, q=q_int)
            
            result.append(f"📊 RSA参数信息:")
            result.append(f"   n = {tool.n}")
            result.append(f"   e = {tool.e}")
            result.append(f"   n的位数: {tool.n.bit_length() if tool.n else 'N/A'}")
            
            # 解密
            result.append(f"\n🔓 开始解密...")
            decrypted = tool.load_and_decrypt_file(cipher_file, format_type)
            
            if decrypted:
                result.append(f"\n✅ 解密成功!")
                result.append(f"📝 明文内容:")
                result.append(f"   {decrypted}")
                
                # 如果结果看起来像flag，特殊标记
                if 'flag{' in decrypted.lower() or 'ctf{' in decrypted.lower():
                    result.append(f"\n🏆 检测到CTF Flag!")
            else:
                result.append(f"\n❌ 解密失败")
                result.append(f"💡 建议:")
                result.append(f"   1. 检查密文格式是否正确")
                result.append(f"   2. 尝试不同的攻击方法")
                result.append(f"   3. 确认公钥和密文是否匹配")
                
        except Exception as e:
            result.append(f"\n❌ 发生错误: {str(e)}")
            
        return "\n".join(result)
        
    def on_decrypt_finished(self, result):
        """解密完成回调"""
        self.result_text.setText(result)
        self.progress_bar.setVisible(False)
        self.decrypt_btn.setEnabled(True)
        
    def on_decrypt_error(self, error):
        """解密错误回调"""
        self.result_text.setText(f"❌ 错误:\n{error}")
        self.progress_bar.setVisible(False)
        self.decrypt_btn.setEnabled(True)


class RSAAttacksWidget(QWidget):
    """RSA攻击方法界面"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        title = QLabel("⚔️ RSA攻击方法工具")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 攻击方法选择
        attack_group = QGroupBox("选择攻击方法")
        attack_layout = QVBoxLayout(attack_group)
        
        self.attack_combo = QComboBox()
        attacks = [
            ("small_e_attack", "🔸 小指数攻击 (e=3)"),
            ("wiener_attack", "🔍 Wiener攻击 (小d)"),
            ("common_modulus_attack", "🔄 共模攻击"),
            ("hastad_broadcast_attack", "📡 Håstad广播攻击"),
            ("fermat_factorization_attack", "🧮 费马分解攻击"),
            ("low_private_exponent_attack", "🔑 低私钥指数攻击")
        ]
        
        for attack_id, attack_name in attacks:
            self.attack_combo.addItem(attack_name, attack_id)
            
        attack_layout.addWidget(self.attack_combo)
        
        # 攻击方法说明
        self.attack_description = QTextEdit()
        self.attack_description.setMaximumHeight(80)
        self.attack_description.setPlaceholderText("选择攻击方法查看详细说明...")
        attack_layout.addWidget(self.attack_description)
        
        self.attack_combo.currentTextChanged.connect(self.update_attack_description)
        layout.addWidget(attack_group)
        
        # 参数输入区域
        params_group = QGroupBox("攻击参数")
        params_layout = QGridLayout(params_group)
        
        # RSA基础参数
        params_layout.addWidget(QLabel("RSA模数 n:"), 0, 0)
        self.n_edit = QLineEdit()
        self.n_edit.setPlaceholderText("输入RSA模数n")
        params_layout.addWidget(self.n_edit, 0, 1)
        
        params_layout.addWidget(QLabel("公钥指数 e:"), 1, 0)
        self.e_edit = QLineEdit()
        self.e_edit.setPlaceholderText("输入公钥指数e")
        params_layout.addWidget(self.e_edit, 1, 1)
        
        # 密文输入
        params_layout.addWidget(QLabel("密文 c:"), 2, 0)
        self.c_edit = QLineEdit()
        self.c_edit.setPlaceholderText("输入密文c (对于部分攻击方法)")
        params_layout.addWidget(self.c_edit, 2, 1)
        
        # 共模攻击特殊参数
        params_layout.addWidget(QLabel("第二个密文 c2:"), 3, 0)
        self.c2_edit = QLineEdit()
        self.c2_edit.setPlaceholderText("共模攻击：第二个密文c2")
        params_layout.addWidget(self.c2_edit, 3, 1)
        
        params_layout.addWidget(QLabel("第二个指数 e2:"), 4, 0)
        self.e2_edit = QLineEdit()
        self.e2_edit.setPlaceholderText("共模攻击：第二个公钥指数e2")
        params_layout.addWidget(self.e2_edit, 4, 1)
        
        # 广播攻击参数
        params_layout.addWidget(QLabel("密文列表:"), 5, 0)
        self.ciphers_edit = QTextEdit()
        self.ciphers_edit.setMaximumHeight(60)
        self.ciphers_edit.setPlaceholderText("广播攻击：多个密文，每行一个")
        params_layout.addWidget(self.ciphers_edit, 5, 1)
        
        params_layout.addWidget(QLabel("模数列表:"), 6, 0)
        self.moduli_edit = QTextEdit()
        self.moduli_edit.setMaximumHeight(60)
        self.moduli_edit.setPlaceholderText("广播攻击：多个模数，每行一个")
        params_layout.addWidget(self.moduli_edit, 6, 1)
        
        layout.addWidget(params_group)
        
        # 控制按钮
        btn_layout = QHBoxLayout()
        
        self.attack_btn = QPushButton("⚔️ 执行攻击")
        self.attack_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF6B6B;
                color: white;
                border: none;
                padding: 10px 20px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #FF5252;
            }
        """)
        self.attack_btn.clicked.connect(self.start_attack)
        btn_layout.addWidget(self.attack_btn)
        
        clear_btn = QPushButton("🗑️ 清空")
        clear_btn.clicked.connect(self.clear_all)
        btn_layout.addWidget(clear_btn)
        
        demo_btn = QPushButton("🎯 运行演示")
        demo_btn.clicked.connect(self.run_demo)
        btn_layout.addWidget(demo_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # 结果显示
        result_group = QGroupBox("攻击结果")
        result_layout = QVBoxLayout(result_group)
        
        self.result_text = QTextEdit()
        self.result_text.setFont(QFont("Courier", 10))
        self.result_text.setPlaceholderText("攻击结果将在这里显示...")
        result_layout.addWidget(self.result_text)
        
        layout.addWidget(result_group)
        
        # 初始化描述
        self.update_attack_description()
        
    def update_attack_description(self):
        """更新攻击方法描述"""
        current_attack = self.attack_combo.currentData()
        descriptions = {
            "small_e_attack": "适用于e=3且消息很小的情况。当m^e < n时，可以直接开立方根。",
            "wiener_attack": "当私钥指数d相对较小时(d < n^(1/4)/3)，使用连分数方法攻击。",
            "common_modulus_attack": "当同一消息使用相同模数n但不同公钥指数加密时，需要两个密文。",
            "hastad_broadcast_attack": "当同一消息使用相同小指数e但不同模数加密多次时使用。",
            "fermat_factorization_attack": "当RSA模数的两个质因数p和q非常接近时使用。",
            "low_private_exponent_attack": "当有部分私钥信息泄露时使用（需要dp或dq）。"
        }
        
        desc = descriptions.get(current_attack, "选择攻击方法查看详细说明...")
        self.attack_description.setText(desc)
        
    def clear_all(self):
        """清空所有输入"""
        self.n_edit.clear()
        self.e_edit.clear()
        self.c_edit.clear()
        self.c2_edit.clear()
        self.e2_edit.clear()
        self.ciphers_edit.clear()
        self.moduli_edit.clear()
        self.result_text.clear()
        
    def run_demo(self):
        """运行攻击方法演示"""
        self.result_text.clear()
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.attack_btn.setEnabled(False)
        
        # 创建工作线程运行演示
        self.worker = WorkerThread(self.demo_worker)
        self.worker.finished.connect(self.on_attack_finished)
        self.worker.error.connect(self.on_attack_error)
        self.worker.start()
        
    def demo_worker(self):
        """演示工作函数"""
        try:
            # 导入并运行演示
            from rsa_attacks import demo
            import io
            import sys
            
            # 捕获演示输出
            old_stdout = sys.stdout
            sys.stdout = captured_output = io.StringIO()
            
            try:
                demo()
            finally:
                sys.stdout = old_stdout
                
            return captured_output.getvalue()
        except Exception as e:
            return f"演示运行失败: {str(e)}"
        
    def start_attack(self):
        """开始攻击"""
        current_attack = self.attack_combo.currentData()
        if not current_attack:
            return
            
        self.result_text.clear()
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.attack_btn.setEnabled(False)
        
        # 收集参数
        params = {
            'n': self.n_edit.text().strip(),
            'e': self.e_edit.text().strip(),
            'c': self.c_edit.text().strip(),
            'c2': self.c2_edit.text().strip(),
            'e2': self.e2_edit.text().strip(),
            'ciphers': self.ciphers_edit.toPlainText().strip(),
            'moduli': self.moduli_edit.toPlainText().strip()
        }
        
        # 创建工作线程
        self.worker = WorkerThread(self.attack_worker, current_attack, params)
        self.worker.finished.connect(self.on_attack_finished)
        self.worker.error.connect(self.on_attack_error)
        self.worker.start()
        
    def attack_worker(self, attack_method, params):
        """攻击工作函数"""
        result = []
        
        try:
            result.append(f"🎯 执行攻击: {self.attack_combo.currentText()}")
            result.append(f"⏰ 开始时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            result.append("\n" + "="*50)
            
            # 参数验证和转换
            n = int(params['n']) if params['n'] else None
            e = int(params['e']) if params['e'] else None
            c = int(params['c']) if params['c'] else None
            
            if attack_method == "small_e_attack":
                if not all([n, e, c]):
                    return "❌ 小指数攻击需要n, e, c参数"
                    
                attack_result = RSAAttacks.small_e_attack(c, n, e)
                if attack_result:
                    result.append(f"✅ 攻击成功!")
                    result.append(f"📝 解密结果: {attack_result}")
                else:
                    result.append(f"❌ 攻击失败")
                    
            elif attack_method == "wiener_attack":
                if not all([n, e]):
                    return "❌ Wiener攻击需要n, e参数"
                    
                d, p, q = RSAAttacks.wiener_attack(n, e)
                if d:
                    result.append(f"✅ Wiener攻击成功!")
                    result.append(f"🔑 私钥d: {d}")
                    result.append(f"🔢 质因数p: {p}")
                    result.append(f"🔢 质因数q: {q}")
                else:
                    result.append(f"❌ Wiener攻击失败")
                    
            elif attack_method == "common_modulus_attack":
                c2 = int(params['c2']) if params['c2'] else None
                e2 = int(params['e2']) if params['e2'] else None
                
                if not all([n, e, c, c2, e2]):
                    return "❌ 共模攻击需要n, e, c, c2, e2参数"
                    
                attack_result = RSAAttacks.common_modulus_attack(c, c2, e, e2, n)
                if attack_result:
                    result.append(f"✅ 共模攻击成功!")
                    result.append(f"📝 解密结果: {attack_result}")
                else:
                    result.append(f"❌ 共模攻击失败")
                    
            elif attack_method == "hastad_broadcast_attack":
                if not params['ciphers'] or not params['moduli']:
                    return "❌ 广播攻击需要密文列表和模数列表"
                    
                ciphers = [int(c.strip()) for c in params['ciphers'].split('\n') if c.strip()]
                moduli = [int(m.strip()) for m in params['moduli'].split('\n') if m.strip()]
                
                attack_result = RSAAttacks.hastad_broadcast_attack(ciphers, moduli, e or 3)
                if attack_result:
                    result.append(f"✅ 广播攻击成功!")
                    result.append(f"📝 解密结果: {attack_result}")
                else:
                    result.append(f"❌ 广播攻击失败")
                    
            elif attack_method == "fermat_factorization_attack":
                if not n:
                    return "❌ 费马分解需要n参数"
                    
                p, q = RSAAttacks.fermat_factorization_attack(n)
                if p and q:
                    result.append(f"✅ 费马分解成功!")
                    result.append(f"🔢 质因数p: {p}")
                    result.append(f"🔢 质因数q: {q}")
                    result.append(f"✔️ 验证: p*q = {p*q} == n = {n}: {p*q == n}")
                else:
                    result.append(f"❌ 费马分解失败")
                    
            else:
                result.append(f"❌ 未实现的攻击方法: {attack_method}")
                
            result.append("\n" + "="*50)
            result.append(f"⏰ 完成时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
        except ValueError as e:
            result.append(f"❌ 参数错误: {str(e)}")
        except Exception as e:
            result.append(f"❌ 攻击过程中发生错误: {str(e)}")
            
        return "\n".join(result)
        
    def on_attack_finished(self, result):
        """攻击完成回调"""
        self.result_text.setText(result)
        self.progress_bar.setVisible(False)
        self.attack_btn.setEnabled(True)
        
    def on_attack_error(self, error):
        """攻击错误回调"""
        self.result_text.setText(f"❌ 错误:\n{error}")
        self.progress_bar.setVisible(False)
        self.attack_btn.setEnabled(True)


class FactorToolWidget(QWidget):
    """RSA因数分解工具界面"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        title = QLabel("🧮 因数分解工具")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 输入区域
        input_group = QGroupBox("输入要分觢的数字")
        input_layout = QVBoxLayout(input_group)
        
        # 数字输入
        number_layout = QHBoxLayout()
        number_layout.addWidget(QLabel("数字 n:"))
        self.number_edit = QLineEdit()
        self.number_edit.setPlaceholderText("输入要分觢的数字 (支持十进制或十六进制)")
        number_layout.addWidget(self.number_edit)
        input_layout.addLayout(number_layout)
        
        # 数字格式
        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("数字格式:"))
        self.format_combo = QComboBox()
        self.format_combo.addItems(["decimal", "hex"])
        format_layout.addWidget(self.format_combo)
        format_layout.addStretch()
        input_layout.addLayout(format_layout)
        
        layout.addWidget(input_group)
        
        # 分觢方法选择
        method_group = QGroupBox("分觢方法")
        method_layout = QVBoxLayout(method_group)
        
        self.method_combo = QComboBox()
        methods = [
            ("online", "🌐 在线分觢 (FactorDB)"),
            ("trial_division", "🔢 试除法"),
            ("fermat", "🧮 费马分觢"),
            ("pollard_rho", "🌀 Pollard's Rho"),
            ("auto", "🤖 自动选择")
        ]
        
        for method_id, method_name in methods:
            self.method_combo.addItem(method_name, method_id)
            
        method_layout.addWidget(self.method_combo)
        
        # 方法说明
        self.method_description = QTextEdit()
        self.method_description.setMaximumHeight(80)
        self.method_description.setPlaceholderText("选择分觢方法查看详细说明...")
        method_layout.addWidget(self.method_description)
        
        self.method_combo.currentTextChanged.connect(self.update_method_description)
        layout.addWidget(method_group)
        
        # 参数设置
        params_group = QGroupBox("参数设置")
        params_layout = QGridLayout(params_group)
        
        # 试除法参数
        params_layout.addWidget(QLabel("试除法限制:"), 0, 0)
        self.trial_limit_spin = QSpinBox()
        self.trial_limit_spin.setRange(1000, 10000000)
        self.trial_limit_spin.setValue(1000000)
        params_layout.addWidget(self.trial_limit_spin, 0, 1)
        
        # 费马分觢参数
        params_layout.addWidget(QLabel("费马迭代限制:"), 1, 0)
        self.fermat_limit_spin = QSpinBox()
        self.fermat_limit_spin.setRange(1000, 100000000)
        self.fermat_limit_spin.setValue(10000000)
        params_layout.addWidget(self.fermat_limit_spin, 1, 1)
        
        # Pollard's Rho参数
        params_layout.addWidget(QLabel("Pollard's Rho迭代:"), 2, 0)
        self.pollard_limit_spin = QSpinBox()
        self.pollard_limit_spin.setRange(1000, 100000000)
        self.pollard_limit_spin.setValue(1000000)
        params_layout.addWidget(self.pollard_limit_spin, 2, 1)
        
        layout.addWidget(params_group)
        
        # 控制按钮
        btn_layout = QHBoxLayout()
        
        self.factor_btn = QPushButton("🔥 开始分觢")
        self.factor_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.factor_btn.clicked.connect(self.start_factorization)
        btn_layout.addWidget(self.factor_btn)
        
        clear_btn = QPushButton("🗑️ 清空")
        clear_btn.clicked.connect(self.clear_all)
        btn_layout.addWidget(clear_btn)
        
        example_btn = QPushButton("📚 加载示例")
        example_btn.clicked.connect(self.load_example)
        btn_layout.addWidget(example_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # 结果显示
        result_group = QGroupBox("分觢结果")
        result_layout = QVBoxLayout(result_group)
        
        self.result_text = QTextEdit()
        self.result_text.setFont(QFont("Courier", 10))
        self.result_text.setPlaceholderText("分觢结果将在这里显示...")
        result_layout.addWidget(self.result_text)
        
        layout.addWidget(result_group)
        
        # 初始化描述
        self.update_method_description()
        
    def update_method_description(self):
        """更新分觢方法描述"""
        current_method = self.method_combo.currentData()
        descriptions = {
            "online": "使用FactorDB在线数据库查询已知的分觢结果。适用于已经被分觢过的数字。",
            "trial_division": "使用试除法分觢。适用于有小质因数的数字。速度较快但只能处理较小的因数。",
            "fermat": "使用费马分觢法。适用于两个质因数接近的情况。对于这种特殊情况速度很快。",
            "pollard_rho": "使用Pollard's Rho算法。适用于中等大小的合数。是一种概率性算法。",
            "auto": "自动选择最适合的分觢方法。先尝试在线查询，然后依次尝试各种算法。"
        }
        
        desc = descriptions.get(current_method, "选择分觢方法查看详细说明...")
        self.method_description.setText(desc)
        
    def clear_all(self):
        """清空所有输入"""
        self.number_edit.clear()
        self.result_text.clear()
        
    def load_example(self):
        """加载示例数据"""
        # 加载一个示例数字（两个较小质数的乘积）
        example_n = str(1009 * 1013)  # = 1022117
        self.number_edit.setText(example_n)
        self.format_combo.setCurrentText("decimal")
        
    def start_factorization(self):
        """开始分觢"""
        number_str = self.number_edit.text().strip()
        if not number_str:
            QMessageBox.warning(self, "参数错误", "请输入要分觢的数字")
            return
            
        self.result_text.clear()
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.factor_btn.setEnabled(False)
        
        # 收集参数
        params = {
            'number': number_str,
            'format': self.format_combo.currentText(),
            'method': self.method_combo.currentData(),
            'trial_limit': self.trial_limit_spin.value(),
            'fermat_limit': self.fermat_limit_spin.value(),
            'pollard_limit': self.pollard_limit_spin.value()
        }
        
        # 创建工作线程
        self.worker = WorkerThread(self.factorization_worker, params)
        self.worker.finished.connect(self.on_factorization_finished)
        self.worker.error.connect(self.on_factorization_error)
        self.worker.start()
        
    def factorization_worker(self, params):
        """分觢工作函数"""
        result = []
        
        try:
            result.append(f"🧮 开始因数分觢...")
            result.append(f"⏰ 开始时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            result.append("\n" + "="*50)
            
            # 数字转换
            number_str = params['number']
            if params['format'] == 'hex':
                if number_str.startswith('0x'):
                    number_str = number_str[2:]
                n = int(number_str, 16)
            else:
                n = int(number_str)
                
            result.append(f"📊 要分觢的数字: {n}")
            result.append(f"📁 数字位数: {n.bit_length()}")
            result.append(f"🔄 选择的方法: {self.method_combo.currentText()}")
            result.append("")
            
            # 创建因数分觢工具
            from factor_tool import FactorTool
            
            factors = None
            method = params['method']
            
            if method == 'online':
                result.append("🌐 尝试在线查询...")
                factors = FactorTool.factorize_online(n)
                
            elif method == 'trial_division':
                result.append(f"🔢 使用试除法 (限制: {params['trial_limit']})...")
                factors = FactorTool.trial_division(n, params['trial_limit'])
                
            elif method == 'fermat':
                result.append(f"🧮 使用费马分觢 (限制: {params['fermat_limit']})...")
                factors = FactorTool.fermat_factorization(n, params['fermat_limit'])
                
            elif method == 'pollard_rho':
                result.append(f"🌀 使用Pollard's Rho (限制: {params['pollard_limit']})...")
                factors = FactorTool.pollard_rho(n, params['pollard_limit'])
                
            elif method == 'auto':
                result.append("🤖 自动选择最佳方法...")
                factors = FactorTool.factor_n(n)
                
            # 处理结果
            if factors and factors[0] is not None and factors[1] is not None:
                # 将元组(p, q)转换为列表
                p, q = factors
                factors_list = [p, q]
                
                result.append("\n✅ 分觢成功!")
                result.append(f"🔢 找到 {len(factors_list)} 个因数:")
                
                for i, factor in enumerate(factors_list, 1):
                    result.append(f"   {i}. {factor} ({factor.bit_length()} bits)")
                    
                # 验证
                product = 1
                for factor in factors_list:
                    product *= factor
                    
                result.append(f"\n✔️ 验证: {' × '.join(map(str, factors_list))} = {product}")
                result.append(f"✔️ 结果正确: {product == n}")
                
                # 如果是RSA相关，提供额外信息
                if len(factors_list) == 2:
                    p, q = factors_list
                    result.append(f"\n🔑 如果这是RSA模数:")
                    result.append(f"   p = {p}")
                    result.append(f"   q = {q}")
                    result.append(f"   φ(n) = (p-1)(q-1) = {(p-1)*(q-1)}")
                    
            else:
                result.append("\n❌ 分觢失败")
                result.append("💡 建议:")
                result.append("   1. 尝试其他分觢方法")
                result.append("   2. 增加迭代限制")
                result.append("   3. 检查数字是否为质数")
                
            result.append("\n" + "="*50)
            result.append(f"⏰ 完成时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
        except ValueError as e:
            result.append(f"❌ 参数错误: {str(e)}")
        except Exception as e:
            result.append(f"❌ 分觢过程中发生错误: {str(e)}")
            
        return "\n".join(result)
        
    def on_factorization_finished(self, result):
        """分觢完成回调"""
        self.result_text.setText(result)
        self.progress_bar.setVisible(False)
        self.factor_btn.setEnabled(True)
        
    def on_factorization_error(self, error):
        """分觢错误回调"""
        self.result_text.setText(f"❌ 错误:\n{error}")
        self.progress_bar.setVisible(False)
        self.factor_btn.setEnabled(True)


class RSAToolWidget(QWidget):
    """RSA工具集界面"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)  # 增加组件间距
        
        title = QLabel("🔧 RSA工具集")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 功能选择
        function_group = QGroupBox("选择功能")
        function_layout = QVBoxLayout(function_group)
        
        self.function_combo = QComboBox()
        functions = [
            ("generate_keys", "🔑 生成RSA密钥对"),
            ("encrypt_message", "🔒 加密消息"),
            ("decrypt_message", "🔓 解密消息"),
            ("analyze_key", "🔍 分析公钥")
        ]
        
        for func_id, func_name in functions:
            self.function_combo.addItem(func_name, func_id)
            
        function_layout.addWidget(self.function_combo)
        layout.addWidget(function_group)
        
        # 参数输入
        params_group = QGroupBox("参数设置")
        params_layout = QFormLayout(params_group)
        
        self.key_size_spin = QSpinBox()
        self.key_size_spin.setRange(512, 4096)
        self.key_size_spin.setValue(2048)
        params_layout.addRow("密钥长度:", self.key_size_spin)
        
        self.message_edit = QTextEdit()
        self.message_edit.setMaximumHeight(120)  # 增加高度从80到120
        self.message_edit.setMinimumHeight(80)   # 设置最小高度
        self.message_edit.setPlaceholderText("输入要加密/解密的消息...")
        self.message_edit.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)  # 自动换行
        params_layout.addRow("消息/密文:", self.message_edit)
        
        # 公钥输入
        self.public_key_edit = QTextEdit()
        self.public_key_edit.setMaximumHeight(100)  # 增加高度从60到100
        self.public_key_edit.setMinimumHeight(60)   # 设置最小高度
        self.public_key_edit.setPlaceholderText("输入RSA公钥 (PEM格式) 或 n,e 参数...")
        self.public_key_edit.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)  # 自动换行
        params_layout.addRow("公钥:", self.public_key_edit)
        
        # 私钥输入
        self.private_key_edit = QTextEdit()
        self.private_key_edit.setMaximumHeight(100)  # 增加高度从60到100
        self.private_key_edit.setMinimumHeight(60)   # 设置最小高度
        self.private_key_edit.setPlaceholderText("输入RSA私钥 (PEM格式) 或 d 参数...")
        self.private_key_edit.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)  # 自动换行
        params_layout.addRow("私钥:", self.private_key_edit)
        
        layout.addWidget(params_group)
        
        # 控制按钮
        btn_layout = QHBoxLayout()
        self.execute_btn = QPushButton("🚀 执行")
        self.execute_btn.clicked.connect(self.execute_function)
        btn_layout.addWidget(self.execute_btn)
        
        clear_btn = QPushButton("🗑️ 清空")
        clear_btn.clicked.connect(self.clear_all)
        btn_layout.addWidget(clear_btn)
        
        # 添加进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        btn_layout.addWidget(self.progress_bar)
        
        layout.addLayout(btn_layout)
        
        # 结果显示
        result_group = QGroupBox("执行结果")
        result_layout = QVBoxLayout(result_group)
        
        self.result_text = QTextEdit()
        self.result_text.setFont(QFont("Courier", 9))  # 稍微减小字体以显示更多内容
        self.result_text.setMinimumHeight(300)  # 设置最小高度300像素
        self.result_text.setMaximumHeight(500)  # 设置最大高度500像素
        self.result_text.setPlaceholderText("执行结果将在这里显示...")
        # 设置文本框可以水平滚动，避免长行被截断
        self.result_text.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        result_layout.addWidget(self.result_text)
        
        layout.addWidget(result_group)
        
    def clear_all(self):
        """清空所有输入和输出"""
        self.message_edit.clear()
        self.public_key_edit.clear()
        self.private_key_edit.clear()
        self.result_text.clear()
    
    def execute_function(self):
        """执行选择的RSA功能"""
        function_id = self.function_combo.currentData()
        if not function_id:
            return
            
        self.result_text.clear()
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.execute_btn.setEnabled(False)
        
        # 创建工作线程
        self.worker = WorkerThread(self.rsa_worker, function_id)
        self.worker.finished.connect(self.on_execution_finished)
        self.worker.error.connect(self.on_execution_error)
        self.worker.start()
    
    def rsa_worker(self, function_id):
        """RSA工具工作函数"""
        result = []
        
        try:
            result.append(f"🔧 执行功能: {self.function_combo.currentText()}")
            result.append(f"⏰ 开始时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            result.append("\n" + "="*50)
            
            if function_id == "generate_keys":
                result.extend(self.generate_rsa_keys())
                
            elif function_id == "encrypt_message":
                result.extend(self.encrypt_message())
                
            elif function_id == "decrypt_message":
                result.extend(self.decrypt_message())
                
            elif function_id == "analyze_key":
                result.extend(self.analyze_public_key())
                
            else:
                result.append(f"❌ 未知功能: {function_id}")
                
            result.append("\n" + "="*50)
            result.append(f"⏰ 完成时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
        except Exception as e:
            result.append(f"❌ 执行过程中发生错误: {str(e)}")
            import traceback
            result.append(f"详细错误信息:\n{traceback.format_exc()}")
            
        return "\n".join(result)
    
    def generate_rsa_keys(self):
        """生成RSA密钥对"""
        result = []
        
        key_size = self.key_size_spin.value()
        result.append(f"🔑 生成 {key_size} 位RSA密钥对...")
        
        try:
            from Crypto.PublicKey import RSA
            from Crypto.Util.number import long_to_bytes, bytes_to_long
            
            # 生成密钥对
            key = RSA.generate(key_size)
            
            # 提取参数
            n = key.n
            e = key.e
            d = key.d
            p = key.p
            q = key.q
            
            result.append("\n✅ 密钥生成成功!")
            result.append("\n📋 密钥参数:")
            result.append(f"   模数 n = {n}")
            result.append(f"   公钥指数 e = {e}")
            result.append(f"   私钥指数 d = {d}")
            result.append(f"   质因数 p = {p}")
            result.append(f"   质因数 q = {q}")
            result.append(f"   密钥长度: {key_size} 位")
            
            # PEM格式输出
            public_pem = key.publickey().export_key(format='PEM').decode()
            private_pem = key.export_key(format='PEM').decode()
            
            result.append("\n📄 PEM格式公钥:")
            result.append(public_pem)
            
            result.append("\n🔐 PEM格式私钥:")
            result.append(private_pem)
            
            # 验证
            result.append("\n🧪 密钥验证:")
            test_message = b"Hello RSA!"
            test_int = bytes_to_long(test_message)
            
            # 加密测试
            ciphertext = pow(test_int, e, n)
            # 解密测试
            decrypted_int = pow(ciphertext, d, n)
            decrypted_message = long_to_bytes(decrypted_int)
            
            result.append(f"   测试消息: {test_message.decode()}")
            result.append(f"   加密结果: {ciphertext}")
            result.append(f"   解密结果: {decrypted_message.decode()}")
            result.append(f"   验证成功: {test_message == decrypted_message}")
            
        except Exception as e:
            result.append(f"❌ 密钥生成失败: {str(e)}")
            
        return result
    
    def encrypt_message(self):
        """加密消息"""
        result = []
        
        message = self.message_edit.toPlainText().strip()
        public_key_text = self.public_key_edit.toPlainText().strip()
        
        if not message:
            result.append("❌ 请输入要加密的消息")
            return result
            
        if not public_key_text:
            result.append("❌ 请输入RSA公钥")
            return result
        
        result.append(f"🔒 加密消息: {message}")
        
        try:
            from Crypto.PublicKey import RSA
            from Crypto.Cipher import PKCS1_OAEP
            from Crypto.Util.number import bytes_to_long, long_to_bytes
            import base64
            
            # 尝试解析公钥
            try:
                # 尝试PEM格式
                if "-----BEGIN" in public_key_text:
                    public_key = RSA.import_key(public_key_text)
                    n = public_key.n
                    e = public_key.e
                else:
                    # 尝试解析n,e格式
                    if ',' in public_key_text:
                        parts = public_key_text.split(',')
                        n = int(parts[0].strip())
                        e = int(parts[1].strip())
                    else:
                        result.append("❌ 公钥格式错误，请输入PEM格式或n,e格式")
                        return result
                        
            except Exception as e:
                result.append(f"❌ 公钥解析失败: {str(e)}")
                return result
            
            result.append(f"\n📋 使用的公钥参数:")
            result.append(f"   n = {n}")
            result.append(f"   e = {e}")
            result.append(f"   密钥长度: {n.bit_length()} 位")
            
            # 加密消息
            message_bytes = message.encode('utf-8')
            message_int = bytes_to_long(message_bytes)
            
            result.append(f"\n🔢 消息转换:")
            result.append(f"   原始消息: {message}")
            result.append(f"   消息字节: {message_bytes}")
            result.append(f"   消息整数: {message_int}")
            
            # 检查消息长度
            if message_int >= n:
                result.append("❌ 错误: 消息太长，超过了RSA模数范围")
                result.append("💡 建议: 使用更长的密钥或更短的消息")
                return result
            
            # 执行RSA加密
            ciphertext = pow(message_int, e, n)
            
            result.append(f"\n✅ 加密成功!")
            result.append(f"   密文 (十进制): {ciphertext}")
            result.append(f"   密文 (十六进制): {hex(ciphertext)}")
            
            # Base64编码
            ciphertext_bytes = long_to_bytes(ciphertext)
            ciphertext_b64 = base64.b64encode(ciphertext_bytes).decode()
            result.append(f"   密文 (Base64): {ciphertext_b64}")
            
        except Exception as e:
            result.append(f"❌ 加密失败: {str(e)}")
            
        return result
    
    def decrypt_message(self):
        """解密消息"""
        result = []
        
        ciphertext_str = self.message_edit.toPlainText().strip()
        private_key_text = self.private_key_edit.toPlainText().strip()
        
        if not ciphertext_str:
            result.append("❌ 请输入要解密的密文")
            return result
            
        if not private_key_text:
            result.append("❌ 请输入RSA私钥")
            return result
        
        result.append(f"🔓 解密密文...")
        
        try:
            from Crypto.PublicKey import RSA
            from Crypto.Util.number import bytes_to_long, long_to_bytes
            import base64
            
            # 解析私钥
            try:
                if "-----BEGIN" in private_key_text:
                    private_key = RSA.import_key(private_key_text)
                    n = private_key.n
                    d = private_key.d
                else:
                    # 解析d参数（需要配合公钥中的n）
                    d = int(private_key_text.strip())
                    # 尝试从公钥获取n
                    public_key_text = self.public_key_edit.toPlainText().strip()
                    if public_key_text:
                        if "-----BEGIN" in public_key_text:
                            public_key = RSA.import_key(public_key_text)
                            n = public_key.n
                        elif ',' in public_key_text:
                            n = int(public_key_text.split(',')[0].strip())
                        else:
                            result.append("❌ 需要提供公钥中的模数n")
                            return result
                    else:
                        result.append("❌ 需要提供公钥参数")
                        return result
                        
            except Exception as e:
                result.append(f"❌ 私钥解析失败: {str(e)}")
                return result
            
            result.append(f"\n📋 使用的私钥参数:")
            result.append(f"   n = {n}")
            result.append(f"   d = {d}")
            
            # 解析密文
            try:
                # 尝试不同格式
                if ciphertext_str.startswith('0x'):
                    # 十六进制
                    ciphertext = int(ciphertext_str, 16)
                elif ciphertext_str.isdigit():
                    # 十进制
                    ciphertext = int(ciphertext_str)
                else:
                    # 尝试Base64
                    ciphertext_bytes = base64.b64decode(ciphertext_str)
                    ciphertext = bytes_to_long(ciphertext_bytes)
                    
            except Exception as e:
                result.append(f"❌ 密文格式错误: {str(e)}")
                return result
            
            result.append(f"\n🔢 密文信息:")
            result.append(f"   密文整数: {ciphertext}")
            
            # 执行RSA解密
            decrypted_int = pow(ciphertext, d, n)
            
            try:
                decrypted_bytes = long_to_bytes(decrypted_int)
                decrypted_message = decrypted_bytes.decode('utf-8')
                
                result.append(f"\n✅ 解密成功!")
                result.append(f"   明文整数: {decrypted_int}")
                result.append(f"   明文字节: {decrypted_bytes}")
                result.append(f"   明文消息: {decrypted_message}")
                
                # 检测CTF flag
                if 'flag{' in decrypted_message.lower() or 'ctf{' in decrypted_message.lower():
                    result.append(f"\n🏆 检测到CTF Flag!")
                    
            except Exception as e:
                result.append(f"\n⚠️ 解密完成，但明文解码失败: {str(e)}")
                result.append(f"   明文整数: {decrypted_int}")
                result.append(f"   明文十六进制: {hex(decrypted_int)}")
                
        except Exception as e:
            result.append(f"❌ 解密失败: {str(e)}")
            
        return result
    
    def analyze_public_key(self):
        """分析公钥"""
        result = []
        
        public_key_text = self.public_key_edit.toPlainText().strip()
        
        if not public_key_text:
            result.append("❌ 请输入要分析的RSA公钥")
            return result
        
        result.append(f"🔍 分析RSA公钥...")
        
        try:
            from Crypto.PublicKey import RSA
            from math_utils import gcd
            import math
            
            # 解析公钥
            try:
                if "-----BEGIN" in public_key_text:
                    public_key = RSA.import_key(public_key_text)
                    n = public_key.n
                    e = public_key.e
                else:
                    # 解析n,e格式
                    if ',' in public_key_text:
                        parts = public_key_text.split(',')
                        n = int(parts[0].strip())
                        e = int(parts[1].strip())
                    else:
                        result.append("❌ 公钥格式错误")
                        return result
                        
            except Exception as e:
                result.append(f"❌ 公钥解析失败: {str(e)}")
                return result
            
            result.append(f"\n📋 公钥参数:")
            result.append(f"   模数 n = {n}")
            result.append(f"   公钥指数 e = {e}")
            result.append(f"   密钥长度: {n.bit_length()} 位")
            
            # 安全性分析
            result.append(f"\n🔒 安全性分析:")
            
            # 检查密钥长度
            bit_length = n.bit_length()
            if bit_length < 1024:
                result.append(f"   ⚠️  密钥长度过短 ({bit_length} 位) - 不安全")
            elif bit_length < 2048:
                result.append(f"   ⚠️  密钥长度较短 ({bit_length} 位) - 中等安全")
            else:
                result.append(f"   ✅ 密钥长度合适 ({bit_length} 位) - 高安全")
            
            # 检查公钥指数
            common_e_values = [3, 17, 65537]
            if e in common_e_values:
                result.append(f"   ✅ 使用常见公钥指数 e = {e}")
                if e == 3:
                    result.append(f"   ⚠️  e=3 可能存在小指数攻击风险")
            else:
                result.append(f"   ℹ️  使用自定义公钥指数 e = {e}")
            
            # 检查gcd(e, n-1)
            gcd_result = gcd(e, n-1)
            if gcd_result == 1:
                result.append(f"   ✅ gcd(e, n-1) = 1 - 参数正确")
            else:
                result.append(f"   ❌ gcd(e, n-1) = {gcd_result} ≠ 1 - 参数错误")
            
            # 尝试简单的因数分解
            result.append(f"\n🧮 尝试简单因数分解:")
            
            # 检查小质数因子
            small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
            factors_found = []
            temp_n = n
            
            for p in small_primes:
                while temp_n % p == 0:
                    factors_found.append(p)
                    temp_n //= p
            
            if factors_found:
                result.append(f"   ⚠️  发现小质数因子: {factors_found}")
                result.append(f"   ❌ 这是一个弱密钥!")
            else:
                result.append(f"   ✅ 未发现明显的小质数因子")
            
            # 检查是否为完全平方数
            sqrt_n = int(math.sqrt(n))
            if sqrt_n * sqrt_n == n:
                result.append(f"   ❌ n是完全平方数! sqrt(n) = {sqrt_n}")
            
            # 提供攻击建议
            result.append(f"\n💡 可能的攻击方法:")
            if e == 3:
                result.append(f"   • 小指数攻击 (e=3)")
            if bit_length < 1024:
                result.append(f"   • 暴力分解 (密钥太短)")
            result.append(f"   • Wiener攻击 (如果d很小)")
            result.append(f"   • 费马分解 (如果p和q接近)")
            result.append(f"   • FactorDB在线查询")
            
        except Exception as e:
            result.append(f"❌ 分析失败: {str(e)}")
            
        return result
    
    def on_execution_finished(self, result):
        """执行完成回调"""
        self.result_text.setText(result)
        self.progress_bar.setVisible(False)
        self.execute_btn.setEnabled(True)
        
    def on_execution_error(self, error):
        """执行错误回调"""
        self.result_text.setText(f"❌ 错误:\n{error}")
        self.progress_bar.setVisible(False)
        self.execute_btn.setEnabled(True)


class ExamplesWidget(QWidget):
    """RSA使用示例界面"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        title = QLabel("📚 RSA CTF工具集使用示例")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 示例内容
        content = QTextEdit()
        content.setReadOnly(True)
        examples_text = """
🚀 快速开始

欢迎使用RSA CTF工具集! 🎉

📚 主要功能：
1. 快速RSA解密 - 自动识别和解密RSA密文
2. RSA攻击方法 - 包含多种常见的RSA攻击技术
3. 因数分解工具 - 分觢RSA模数的多种算法
4. RSA工具集 - 完整的RSA加密、解密功能

🚀 快速开始：
1. 点击上方的“快速解密”标签页
2. 上传你的RSA公钥和密文文件
3. 点击“开始解密”按钮

⚠️ 注意事项：
- 仅供学习和合法的CTF比赛使用
- 请勿用于非法目的

🔸 小指数攻击示例：
当e=3且消息很小时，可以直接开立方根解密。

🔍 Wiener攻击示例：
当私钥指数d相对较小时，使用连分数方法攻击。

🔄 共模攻击示例：
当同一消息使用相同模数但不同公钥指数加密时使用。
        """
        content.setText(examples_text)
        layout.addWidget(content)


class RSAToolsGUI(QMainWindow):
    """主GUI窗口"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("🔐 RSA CTF工具集 - GUI版本")
        self.setGeometry(100, 100, 1200, 800)
        
        # 设置窗口图标
        logo_pixmap = load_logo("icon")
        if logo_pixmap:
            rounded_icon = create_rounded_pixmap(logo_pixmap, 8)
            self.setWindowIcon(QIcon(rounded_icon))
        
        # 创建中央小部件和标签页
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        
        # 创建标签页容器
        tab_widget = QTabWidget()
        
        # 添加各个功能标签页
        tab_widget.addTab(QuickDecryptWidget(), "🚀 快速解密")
        tab_widget.addTab(RSAAttacksWidget(), "⚔️ RSA攻击")
        tab_widget.addTab(FactorToolWidget(), "🧮 因数分解")
        tab_widget.addTab(RSAToolWidget(), "🔧 RSA工具集")
        tab_widget.addTab(ExamplesWidget(), "📚 使用示例")
        
        layout.addWidget(tab_widget)
        
        # 创建状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready - RSA CTF工具集已启动")
        
        # 创建菜单栏
        self.create_menu_bar()
        
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu('文件(&F)')
        
        # 帮助菜单
        help_menu = menubar.addMenu('帮助(&H)')
        
        about_action = QAction('关于(&A)', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
    def show_about(self):
        """显示关于对话框"""
        # 创建自定义对话框
        dialog = QDialog(self)
        dialog.setWindowTitle("关于RSA CTF工具集")
        dialog.setFixedSize(500, 600)
        
        layout = QVBoxLayout(dialog)
        
        # 添加logo
        logo_pixmap = load_logo("about")
        if logo_pixmap:
            logo_label = QLabel()
            rounded_logo = create_rounded_pixmap(logo_pixmap, 15)
            logo_label.setPixmap(rounded_logo)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            # 添加阴影效果
            logo_label.setStyleSheet("""
                QLabel {
                    background-color: transparent;
                    padding: 5px;
                }
            """)
            layout.addWidget(logo_label)
        
        # 添加信息文本
        info_text = QLabel("""
            <h2>RSA CTF工具集 v1.0.0</h2>
            <p>专为CTF比赛中RSA相关题目设计的强大工具集</p>
            <p><b>主要功能:</b></p>
            <ul>
            <li>快速RSA解密</li>
            <li>多种RSA攻击方法</li>
            <li>因数分解工具</li>
            <li>智能参数识别</li>
            </ul>
            <p><b>技术栈:</b> Python 3.7+, PyQt6, pycryptodome, gmpy2</p>
            <p><b>作者:</b> RSA CTF Tools Team</p>
            <p><b>许可:</b> MIT License</p>
            <p style="color: red;"><b>注意:</b> 仅供学习和合法的CTF比赛使用</p>
        """)
        info_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_text.setWordWrap(True)
        layout.addWidget(info_text)
        
        # 添加确定按钮
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        button_box.accepted.connect(dialog.accept)
        layout.addWidget(button_box)
        
        dialog.exec()


def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 设置应用程序属性
    app.setApplicationName("RSA CTF工具集")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("RSA CTF Tools Team")
    
    # 设置应用程序图标
    logo_pixmap = load_logo("large")
    if logo_pixmap:
        rounded_app_icon = create_rounded_pixmap(logo_pixmap, 20)
        app.setWindowIcon(QIcon(rounded_app_icon))
    
    # 设置应用程序样式
    app.setStyleSheet("""
        QMainWindow {
            background-color: #f5f5f5;
        }
        QGroupBox {
            font-weight: bold;
            border: 2px solid #cccccc;
            border-radius: 5px;
            margin-top: 1ex;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }
        QLineEdit {
            border: 1px solid #ddd;
            border-radius: 3px;
            padding: 5px;
            font-size: 12px;
        }
        QTextEdit {
            border: 1px solid #ddd;
            border-radius: 3px;
            font-family: "SF Mono", Monaco, Menlo, monospace;
        }
        QPushButton {
            border: 1px solid #ddd;
            border-radius: 3px;
            padding: 5px 15px;
            background-color: white;
        }
        QPushButton:hover {
            background-color: #e6e6e6;
        }
    """)
    
    # 检查依赖
    try:
        import gmpy2
        import rsa
        from Crypto.Util.number import long_to_bytes
    except ImportError as e:
        QMessageBox.critical(None, "依赖错误", 
            f"缺少必要的依赖库: {e}\n\n"
            "请运行以下命令安装:\n"
            "pip install pycryptodome gmpy2 rsa requests PyQt6")
        sys.exit(1)
    
    # 创建并显示主窗口
    window = RSAToolsGUI()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()