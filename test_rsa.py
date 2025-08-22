#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA CTF工具测试脚本
生成测试用的公钥、私钥和加密文件
"""

from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5
import base64
import rsa
import random

def generate_test_case():
    """生成测试用例"""
    print("[*] 生成RSA测试用例...")
    
    # 使用您示例中的p和q
    p = 863653476616376575308866344984576466644942572246900013156919
    q = 965445304326998194798282228842484732438457170595999523426901
    
    n = p * q
    e = 65537
    phi_n = (p - 1) * (q - 1)
    
    # 计算d
    import gmpy2
    d = int(gmpy2.invert(e, phi_n))
    
    print(f"[+] RSA参数:")
    print(f"p = {p}")
    print(f"q = {q}")
    print(f"n = {n}")
    print(f"e = {e}")
    print(f"d = {d}")
    
    # 生成公钥文件
    public_key = RSA.construct((n, e))
    with open('key.pub', 'wb') as f:
        f.write(public_key.exportKey('PEM'))
    print("[+] 生成公钥文件: key.pub")
    
    # 生成测试消息
    message = "flag{test_rsa_tool}"
    print(f"[+] 测试消息: {message}")
    
    # 加密消息
    private_key = rsa.PrivateKey(n, e, d, p, q)
    public_key_rsa = rsa.PublicKey(n, e)
    
    encrypted = rsa.encrypt(message.encode('utf-8'), public_key_rsa)
    encrypted_b64 = base64.b64encode(encrypted).decode('utf-8')
    
    # 保存加密文件
    with open('flag.b64', 'w') as f:
        f.write(encrypted_b64)
    print("[+] 生成密文文件: flag.b64")
    
    print("\n[+] 测试用例生成完成!")
    print("现在可以使用以下命令测试:")
    print("python3 quick_rsa.py key.pub flag.b64")
    
    return message

def test_tools():
    """测试工具"""
    print("\n" + "="*50)
    print("测试RSA工具")
    print("="*50)
    
    # 生成测试用例
    original_message = generate_test_case()
    
    print("\n[*] 测试quick_rsa.py...")
    import subprocess
    import sys
    
    try:
        result = subprocess.run([sys.executable, 'quick_rsa.py', 'key.pub', 'flag.b64'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("[+] quick_rsa.py 执行成功")
            print("输出:")
            print(result.stdout)
        else:
            print("[-] quick_rsa.py 执行失败")
            print("错误:")
            print(result.stderr)
    except Exception as e:
        print(f"[-] 测试失败: {e}")

if __name__ == "__main__":
    test_tools()