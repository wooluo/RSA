#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA快速解密脚本
基于您提供的代码优化，适用于CTF中的常见RSA题目
"""

from Crypto.PublicKey import RSA
import gmpy2
import rsa
import base64
import requests
import json
import os
from math_utils import invert

def factorize_online(n):
    """在线分解n"""
    print(f"[*] 尝试在线分解 n...")
    
    # 尝试factordb.com
    try:
        url = f"http://factordb.com/api?query={n}"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data['status'] == 'FF':  # Fully Factored
            factors = [int(f[0]) for f in data['factors']]
            if len(factors) == 2:
                p, q = factors[0], factors[1]
                print(f"[+] FactorDB分解成功!")
                print(f"p = {p}")
                print(f"q = {q}")
                return p, q
        else:
            print(f"[-] FactorDB状态: {data['status']}")
    except Exception as e:
        print(f"[-] FactorDB查询失败: {e}")
    
    return None, None

def quick_decrypt(pub_key_file, cipher_file, p=None, q=None):
    """快速解密函数"""
    
    # 1. 加载公钥
    try:
        with open(pub_key_file, "rb") as f:
            pu = RSA.importKey(f.read())
        n = pu.n
        e = pu.e
        print(f"[+] 成功加载公钥")
        print(f"n = {n}")
        print(f"e = {e}")
        print(f"n的位数: {n.bit_length()}")
    except Exception as ex:
        print(f"[-] 加载公钥失败: {ex}")
        return None
    
    # 2. 获取p和q
    if p is None or q is None:
        print("[*] 尝试分解n...")
        p, q = factorize_online(n)
        
        if p is None or q is None:
            print("[-] 无法分解n，请手动提供p和q")
            return None
    else:
        print(f"[+] 使用提供的p和q")
        print(f"p = {p}")
        print(f"q = {q}")
    
    # 3. 验证p*q = n
    if p * q != n:
        print(f"[-] 错误: p * q = {p * q} ≠ n = {n}")
        return None
    
    # 4. 计算私钥
    fn = (p - 1) * (q - 1)
    try:
        d = int(invert(e, fn))
        print(f"[+] 成功计算私钥 d")
    except Exception as ex:
        print(f"[-] 计算私钥失败: {ex}")
        return None
    
    # 5. 创建私钥对象
    try:
        pri = rsa.PrivateKey(n, e, d, p, q)
        print(f"[+] 创建私钥对象成功")
    except Exception as ex:
        print(f"[-] 创建私钥对象失败: {ex}")
        return None
    
    # 6. 解密
    try:
        with open(cipher_file, "r") as fl:
            data = fl.read().strip()
        
        # 尝试base64解码
        try:
            datas = base64.b64decode(data)
            print(f"[+] Base64解码成功")
        except:
            # 如果不是base64，尝试直接作为bytes
            datas = data.encode()
        
        # RSA解密
        m = rsa.decrypt(datas, pri)
        
        # 尝试不同编码
        for encoding in ['ascii', 'utf-8', 'latin-1']:
            try:
                result = m.decode(encoding)
                print(f"[+] 解密成功! ({encoding}编码)")
                return result
            except:
                continue
        
        # 如果无法解码，返回原始bytes的十六进制表示
        print(f"[+] 解密成功! (hex格式)")
        return m.hex()
        
    except Exception as ex:
        print(f"[-] 解密失败: {ex}")
        return None

def main():
    import sys
    
    if len(sys.argv) < 3:
        print("用法1: python3 quick_rsa.py <公钥文件> <密文文件>")
        print("用法2: python3 quick_rsa.py <公钥文件> <密文文件> <p> <q>")
        print()
        print("示例:")
        print("python3 quick_rsa.py key.pub flag.b64")
        print("python3 quick_rsa.py key.pub flag.b64 863653476616376575308866344984576466644942572246900013156919 965445304326998194798282228842484732438457170595999523426901")
        return
    
    pub_key_file = sys.argv[1]
    cipher_file = sys.argv[2]
    
    p = None
    q = None
    if len(sys.argv) >= 5:
        p = int(sys.argv[3])
        q = int(sys.argv[4])
    
    result = quick_decrypt(pub_key_file, cipher_file, p, q)
    
    if result:
        print(f"\n" + "="*50)
        print(f"解密结果: {result}")
        print("="*50)
    else:
        print("\n[-] 解密失败")

if __name__ == "__main__":
    main()