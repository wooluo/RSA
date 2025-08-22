#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA CTF工具集
专为CTF比赛中的RSA相关题目设计
支持多种攻击方法和解密技术
"""

import os
import sys
import base64
import gmpy2
import rsa
import hashlib
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5, PKCS1_OAEP
from Crypto.Util.number import inverse, long_to_bytes, bytes_to_long, getPrime
import requests
import json
import argparse
from typing import Optional, Tuple, List

class RSACTFTool:
    def __init__(self):
        self.n = None
        self.e = None
        self.d = None
        self.p = None
        self.q = None
        self.phi = None
        self.public_key = None
        self.private_key = None
        
    def load_public_key(self, key_path: str) -> bool:
        """加载公钥文件"""
        try:
            with open(key_path, 'rb') as f:
                key_data = f.read()
                
            # 尝试不同的格式加载公钥
            try:
                # PEM格式
                pub_key = RSA.importKey(key_data)
                self.n = pub_key.n
                self.e = pub_key.e
                self.public_key = pub_key
                print(f"[+] 成功加载公钥: n={self.n}, e={self.e}")
                return True
            except:
                # 尝试从文件中提取n和e
                content = key_data.decode('utf-8').strip()
                if 'n=' in content and 'e=' in content:
                    lines = content.split('\n')
                    for line in lines:
                        if line.startswith('n='):
                            self.n = int(line.split('=')[1].strip())
                        elif line.startswith('e='):
                            self.e = int(line.split('=')[1].strip())
                    if self.n and self.e:
                        print(f"[+] 成功提取n和e: n={self.n}, e={self.e}")
                        return True
        except Exception as e:
            print(f"[-] 加载公钥失败: {e}")
            return False
            
    def set_params(self, n: int, e: int, d: int = None, p: int = None, q: int = None):
        """手动设置RSA参数"""
        self.n = n
        self.e = e
        self.d = d
        self.p = p
        self.q = q
        if p and q:
            self.phi = (p - 1) * (q - 1)
        print(f"[+] 设置RSA参数: n={n}, e={e}")
        
    def factorize_online(self, n: int) -> Optional[Tuple[int, int]]:
        """使用在线数据库分解n"""
        print(f"[*] 尝试在线分解 n={n}")
        
        # 尝试factordb.com
        try:
            url = f"http://factordb.com/api?query={n}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if data['status'] == 'FF':  # Fully Factored
                factors = [int(f[0]) for f in data['factors']]
                if len(factors) == 2:
                    p, q = factors[0], factors[1]
                    print(f"[+] FactorDB分解成功: p={p}, q={q}")
                    return p, q
        except Exception as e:
            print(f"[-] FactorDB查询失败: {e}")
            
        return None
        
    def small_e_attack(self, ciphertext: int) -> Optional[bytes]:
        """小指数攻击 (e=3时常用)"""
        if self.e != 3:
            return None
            
        print("[*] 尝试小指数攻击 (e=3)")
        
        # 直接开三次方
        m = gmpy2.iroot(ciphertext, 3)[0]
        if pow(m, 3) == ciphertext:
            print("[+] 小指数攻击成功")
            return long_to_bytes(m)
            
        # 尝试添加n的倍数
        for i in range(1, 1000):
            guess = ciphertext + i * self.n
            m = gmpy2.iroot(guess, 3)[0]
            if pow(m, 3) == guess:
                print(f"[+] 小指数攻击成功 (k={i})")
                return long_to_bytes(m)
                
        return None
        
    def wieners_attack(self) -> Optional[int]:
        """Wiener攻击 (当d较小时)"""
        print("[*] 尝试Wiener攻击")
        
        def continued_fractions(n, e):
            """连分数展开"""
            fractions = []
            while e != 0:
                fractions.append(n // e)
                n, e = e, n % e
            return fractions
            
        def convergents(fractions):
            """计算收敛子"""
            convergents_list = []
            for i in range(len(fractions)):
                if i == 0:
                    convergents_list.append((fractions[i], 1))
                elif i == 1:
                    convergents_list.append((fractions[i] * fractions[i-1] + 1, fractions[i]))
                else:
                    p = fractions[i] * convergents_list[i-1][0] + convergents_list[i-2][0]
                    q = fractions[i] * convergents_list[i-1][1] + convergents_list[i-2][1]
                    convergents_list.append((p, q))
            return convergents_list
            
        fractions = continued_fractions(self.e, self.n)
        convergents_list = convergents(fractions)
        
        for k, d in convergents_list:
            if k != 0:
                phi_n = (self.e * d - 1) // k
                # 检查是否找到正确的phi(n)
                discriminant = (self.n - phi_n + 1) ** 2 - 4 * self.n
                if discriminant >= 0:
                    sqrt_discriminant = gmpy2.isqrt(discriminant)
                    if sqrt_discriminant * sqrt_discriminant == discriminant:
                        p = ((self.n - phi_n + 1) + sqrt_discriminant) // 2
                        q = ((self.n - phi_n + 1) - sqrt_discriminant) // 2
                        if p * q == self.n:
                            print(f"[+] Wiener攻击成功: d={d}")
                            self.d = d
                            self.p = p
                            self.q = q
                            return d
        return None
        
    def common_modulus_attack(self, c1: int, c2: int, e1: int, e2: int) -> Optional[bytes]:
        """共模攻击"""
        print("[*] 尝试共模攻击")
        
        # 检查gcd(e1, e2) = 1
        if gmpy2.gcd(e1, e2) != 1:
            print("[-] e1和e2不互质，无法进行共模攻击")
            return None
            
        # 扩展欧几里德算法求解
        _, s, t = gmpy2.gcdext(e1, e2)
        
        if s < 0:
            c1 = gmpy2.invert(c1, self.n)
            s = -s
        if t < 0:
            c2 = gmpy2.invert(c2, self.n)
            t = -t
            
        m = (pow(c1, s, self.n) * pow(c2, t, self.n)) % self.n
        return long_to_bytes(m)
        
    def calculate_private_key(self) -> bool:
        """计算私钥"""
        if not (self.p and self.q):
            # 尝试分解n
            factors = self.factorize_online(self.n)
            if factors:
                self.p, self.q = factors
            else:
                # 尝试Wiener攻击
                d = self.wieners_attack()
                if d:
                    return True
                print("[-] 无法分解n或找到私钥")
                return False
                
        # 计算phi(n)和d
        self.phi = (self.p - 1) * (self.q - 1)
        try:
            self.d = int(gmpy2.invert(self.e, self.phi))
            print(f"[+] 成功计算私钥: d={self.d}")
            return True
        except Exception as e:
            print(f"[-] 计算私钥失败: {e}")
            return False
            
    def decrypt_message(self, ciphertext_data, format_type='base64') -> Optional[str]:
        """解密消息"""
        # 处理密文格式
        if format_type == 'base64':
            try:
                if isinstance(ciphertext_data, str):
                    ciphertext_bytes = base64.b64decode(ciphertext_data)
                else:
                    ciphertext_bytes = ciphertext_data
            except Exception as e:
                print(f"[-] Base64解码失败: {e}")
                return None
        elif format_type == 'hex':
            try:
                if isinstance(ciphertext_data, str):
                    ciphertext_bytes = bytes.fromhex(ciphertext_data)
                else:
                    ciphertext_bytes = ciphertext_data
            except Exception as e:
                print(f"[-] 十六进制解码失败: {e}")
                return None
        elif format_type == 'int':
            ciphertext_int = ciphertext_data
        else:
            ciphertext_bytes = ciphertext_data
            
        if format_type != 'int':
            ciphertext_int = bytes_to_long(ciphertext_bytes)
            
        # 尝试小指数攻击
        if self.e == 3:
            result = self.small_e_attack(ciphertext_int)
            if result:
                try:
                    return result.decode('utf-8')
                except:
                    return result.decode('ascii', errors='ignore')
                    
        # 确保有私钥
        if not self.d:
            if not self.calculate_private_key():
                print("[-] 无法获取私钥")
                return None
                
        # 标准RSA解密
        try:
            # 方法1: 使用rsa库
            if self.p and self.q:
                try:
                    private_key = rsa.PrivateKey(self.n, self.e, self.d, self.p, self.q)
                    if format_type != 'int':
                        decrypted = rsa.decrypt(ciphertext_bytes, private_key)
                    else:
                        # 手动解密
                        m = pow(ciphertext_int, self.d, self.n)
                        decrypted = long_to_bytes(m)
                    return decrypted.decode('utf-8')
                except Exception as e:
                    print(f"[-] rsa库解密失败: {e}")
                    
            # 方法2: 手动解密
            m = pow(ciphertext_int, self.d, self.n)
            decrypted_bytes = long_to_bytes(m)
            
            # 尝试不同的编码
            for encoding in ['utf-8', 'ascii', 'latin-1']:
                try:
                    return decrypted_bytes.decode(encoding)
                except:
                    continue
                    
            return decrypted_bytes.hex()  # 如果无法解码，返回十六进制
            
        except Exception as e:
            print(f"[-] 解密失败: {e}")
            return None
            
    def load_and_decrypt_file(self, file_path: str, format_type='base64') -> Optional[str]:
        """从文件加载并解密密文"""
        try:
            with open(file_path, 'r') as f:
                data = f.read().strip()
            print(f"[+] 从文件加载密文: {file_path}")
            return self.decrypt_message(data, format_type)
        except Exception as e:
            print(f"[-] 读取密文文件失败: {e}")
            return None
            
    def generate_keypair(self, bits=1024, e=65537) -> Tuple[RSA.RsaKey, RSA.RsaKey]:
        """生成RSA密钥对（用于测试）"""
        key = RSA.generate(bits, e=e)
        private_key = key
        public_key = key.publickey()
        return private_key, public_key
        
    def show_info(self):
        """显示当前RSA参数信息"""
        print("\n=== RSA参数信息 ===")
        print(f"n = {self.n}")
        print(f"e = {self.e}")
        if self.d:
            print(f"d = {self.d}")
        if self.p:
            print(f"p = {self.p}")
        if self.q:
            print(f"q = {self.q}")
        if self.phi:
            print(f"φ(n) = {self.phi}")
        print(f"n的位数: {self.n.bit_length() if self.n else 'N/A'}")
        print("==================\n")


def main():
    parser = argparse.ArgumentParser(description='RSA CTF工具集')
    parser.add_argument('-k', '--key', help='公钥文件路径')
    parser.add_argument('-c', '--cipher', help='密文文件路径')
    parser.add_argument('-f', '--format', choices=['base64', 'hex', 'int'], default='base64', help='密文格式')
    parser.add_argument('-n', type=int, help='RSA模数n')
    parser.add_argument('-e', type=int, help='RSA指数e')
    parser.add_argument('-p', type=int, help='RSA质数p')
    parser.add_argument('-q', type=int, help='RSA质数q')
    parser.add_argument('--info', action='store_true', help='显示RSA参数信息')
    parser.add_argument('--factor', action='store_true', help='尝试分解n')
    parser.add_argument('--wiener', action='store_true', help='尝试Wiener攻击')
    
    args = parser.parse_args()
    
    tool = RSACTFTool()
    
    # 加载参数
    if args.key:
        tool.load_public_key(args.key)
    elif args.n and args.e:
        tool.set_params(args.n, args.e, p=args.p, q=args.q)
    else:
        print("请提供公钥文件或n、e参数")
        return
        
    # 显示信息
    if args.info:
        tool.show_info()
        
    # 分解n
    if args.factor and tool.n:
        factors = tool.factorize_online(tool.n)
        if factors:
            tool.p, tool.q = factors
            print(f"[+] 分解成功: p={tool.p}, q={tool.q}")
            
    # Wiener攻击
    if args.wiener:
        tool.wieners_attack()
        
    # 解密
    if args.cipher:
        result = tool.load_and_decrypt_file(args.cipher, args.format)
        if result:
            print(f"\n[+] 解密成功:")
            print(f"明文: {result}")
        else:
            print("[-] 解密失败")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        # 交互模式
        print("=== RSA CTF工具集 ===")
        print("支持的功能:")
        print("1. 自动在线分解n")
        print("2. 小指数攻击 (e=3)")
        print("3. Wiener攻击")
        print("4. 共模攻击")
        print("5. 标准RSA解密")
        print("==================\n")
        
        tool = RSACTFTool()
        
        # 示例用法，基于您提供的代码
        print("示例用法:")
        print("tool = RSACTFTool()")
        print("tool.load_public_key('key.pub')")
        print("result = tool.load_and_decrypt_file('flag.b64')")
        print("print(result)")
    else:
        main()