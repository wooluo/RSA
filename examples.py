#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA CTF工具使用示例
展示如何在Python代码中使用这些工具
"""

from rsa_ctf_tool import RSACTFTool
from rsa_attacks import RSAAttacks
from factor_tool import FactorTool

def example_1_basic_usage():
    """示例1: 基本使用方法"""
    print("=== 示例1: 基本RSA解密 ===")
    
    tool = RSACTFTool()
    
    # 加载公钥
    if tool.load_public_key('key.pub'):
        tool.show_info()
        
        # 解密文件
        result = tool.load_and_decrypt_file('flag.b64', format_type='base64')
        if result:
            print(f"解密成功: {result}")
        else:
            print("解密失败")

def example_2_manual_parameters():
    """示例2: 手动设置参数"""
    print("\n=== 示例2: 手动设置RSA参数 ===")
    
    tool = RSACTFTool()
    
    # 手动设置参数
    n = 833810193564967701912362955539789451139872863794534923259743419423089229206473091408403560311191545764221310666338878019
    e = 65537
    p = 863653476616376575308866344984576466644942572246900013156919
    q = 965445304326998194798282228842484732438457170595999523426901
    
    tool.set_params(n, e, p=p, q=q)
    tool.show_info()
    
    # 解密
    with open('flag.b64', 'r') as f:
        cipher_data = f.read().strip()
    
    result = tool.decrypt_message(cipher_data, format_type='base64')
    if result:
        print(f"解密成功: {result}")

def example_3_factor_only():
    """示例3: 只进行因数分解"""
    print("\n=== 示例3: 因数分解 ===")
    
    n = 833810193564967701912362955539789451139872863794534923259743419423089229206473091408403560311191545764221310666338878019
    
    p, q = FactorTool.factor_n(n)
    if p and q:
        print(f"分解成功: p={p}, q={q}")
    else:
        print("分解失败")

def example_4_attacks():
    """示例4: 各种攻击方法"""
    print("\n=== 示例4: RSA攻击方法 ===")
    
    # 小指数攻击示例 (这里只是演示，实际需要合适的参数)
    print("[*] 小指数攻击演示:")
    n = 12345678901234567890123456789
    e = 3
    m = 123456
    c = pow(m, e, n)
    
    result = RSAAttacks.small_e_attack(c, n, e)
    if result:
        print(f"小指数攻击成功，原消息: {m}")
    else:
        print("小指数攻击失败")

def example_5_comprehensive():
    """示例5: 综合示例 - 模拟真实CTF场景"""
    print("\n=== 示例5: 综合CTF场景 ===")
    
    print("[*] 场景: 你得到了一个公钥文件和一个加密的flag")
    print("[*] 步骤1: 加载并分析公钥")
    
    tool = RSACTFTool()
    tool.load_public_key('key.pub')
    tool.show_info()
    
    print("[*] 步骤2: 尝试分解n")
    if tool.calculate_private_key():
        print("[+] 成功获取私钥")
        
        print("[*] 步骤3: 解密flag")
        result = tool.load_and_decrypt_file('flag.b64')
        if result:
            print(f"[+] CTF flag: {result}")
            return result
    
    print("[-] 标准方法失败，尝试其他攻击...")
    
    # 这里可以尝试各种攻击方法
    if tool.e == 3:
        print("[*] 尝试小指数攻击...")
        # 实现小指数攻击逻辑
    
    return None

if __name__ == "__main__":
    print("RSA CTF工具使用示例")
    print("=" * 50)
    
    # 运行所有示例
    example_1_basic_usage()
    example_2_manual_parameters()
    example_3_factor_only()
    example_4_attacks()
    
    # 综合示例
    flag = example_5_comprehensive()
    
    if flag:
        print(f"\n🎉 成功获取flag: {flag}")
    else:
        print("\n❌ 获取flag失败")
    
    print("\n" + "=" * 50)
    print("更多用法请参考 README.md")