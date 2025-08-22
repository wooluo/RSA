#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA攻击方法集合
包含CTF中常见的RSA攻击技术
"""

import gmpy2
from Crypto.Util.number import inverse, long_to_bytes, bytes_to_long
import requests
import json

class RSAAttacks:
    
    @staticmethod
    def small_e_attack(c, n, e=3):
        """小指数攻击 - 当e很小且消息也很小时"""
        print(f"[*] 尝试小指数攻击 (e={e})")
        
        if e != 3:
            print(f"[-] 此攻击仅适用于e=3，当前e={e}")
            return None
        
        # 直接开立方
        m, exact = gmpy2.iroot(c, e)
        if exact:
            print(f"[+] 小指数攻击成功 (直接开方)")
            return long_to_bytes(m)
        
        # 尝试添加n的倍数 (广播攻击的变种)
        for k in range(1, 1000):
            m, exact = gmpy2.iroot(c + k * n, e)
            if exact:
                print(f"[+] 小指数攻击成功 (k={k})")
                return long_to_bytes(m)
        
        print(f"[-] 小指数攻击失败")
        return None
    
    @staticmethod
    def wiener_attack(n, e):
        """Wiener攻击 - 当d相对较小时"""
        print(f"[*] 尝试Wiener攻击")
        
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
                    p_prev = convergents_list[i-1][0]
                    q_prev = convergents_list[i-1][1]
                    p_prev_prev = convergents_list[i-2][0]
                    q_prev_prev = convergents_list[i-2][1]
                    
                    p = fractions[i] * p_prev + p_prev_prev
                    q = fractions[i] * q_prev + q_prev_prev
                    convergents_list.append((p, q))
            return convergents_list
        
        fractions = continued_fractions(e, n)
        convergents_list = convergents(fractions)
        
        for k, d in convergents_list:
            if k == 0:
                continue
                
            # 检查ed - 1是否能被k整除
            if (e * d - 1) % k != 0:
                continue
            
            phi_n = (e * d - 1) // k
            
            # 检查phi(n)是否合理
            if phi_n >= n:
                continue
            
            # 尝试求解p和q
            discriminant = (n - phi_n + 1) ** 2 - 4 * n
            if discriminant < 0:
                continue
                
            sqrt_discriminant = gmpy2.isqrt(discriminant)
            if sqrt_discriminant * sqrt_discriminant != discriminant:
                continue
            
            p = ((n - phi_n + 1) + sqrt_discriminant) // 2
            q = ((n - phi_n + 1) - sqrt_discriminant) // 2
            
            if p * q == n and p != 1 and q != 1:
                print(f"[+] Wiener攻击成功!")
                print(f"d = {d}")
                print(f"p = {p}")
                print(f"q = {q}")
                return d, p, q
        
        print(f"[-] Wiener攻击失败")
        return None, None, None
    
    @staticmethod
    def common_modulus_attack(c1, c2, e1, e2, n):
        """共模攻击 - 相同n，不同e，加密相同消息"""
        print(f"[*] 尝试共模攻击")
        
        # 检查gcd(e1, e2) = 1
        if gmpy2.gcd(e1, e2) != 1:
            print(f"[-] e1和e2不互质: gcd({e1}, {e2}) = {gmpy2.gcd(e1, e2)}")
            return None
        
        # 扩展欧几里德算法
        gcd, s, t = gmpy2.gcdext(e1, e2)
        
        if s < 0:
            c1 = gmpy2.invert(c1, n)
            s = -s
        if t < 0:
            c2 = gmpy2.invert(c2, n)
            t = -t
        
        m = pow(c1, s, n) * pow(c2, t, n) % n
        print(f"[+] 共模攻击成功!")
        return long_to_bytes(m)
    
    @staticmethod
    def hastad_broadcast_attack(ciphertexts, n_values, e=3):
        """Håstad广播攻击 - 相同消息用相同小e加密多次"""
        print(f"[*] 尝试Håstad广播攻击 (e={e})")
        
        if len(ciphertexts) < e:
            print(f"[-] 需要至少{e}个密文，当前只有{len(ciphertexts)}个")
            return None
        
        # 中国剩余定理
        def chinese_remainder_theorem(remainders, moduli):
            total = 0
            prod = 1
            for mod in moduli:
                prod *= mod
            
            for remainder, mod in zip(remainders, moduli):
                p = prod // mod
                total += remainder * p * gmpy2.invert(p, mod)
            
            return total % prod
        
        # 取前e个密文
        c_list = ciphertexts[:e]
        n_list = n_values[:e]
        
        # 使用中国剩余定理
        result = chinese_remainder_theorem(c_list, n_list)
        
        # 开e次方
        m, exact = gmpy2.iroot(result, e)
        if exact:
            print(f"[+] Håstad广播攻击成功!")
            return long_to_bytes(m)
        
        print(f"[-] Håstad广播攻击失败")
        return None
    
    @staticmethod
    def low_private_exponent_attack(n, e, dp=None, dq=None):
        """低私钥指数攻击的变种"""
        print(f"[*] 尝试低私钥指数相关攻击")
        
        # 如果有dp和dq，尝试恢复p和q
        if dp and dq:
            print(f"[*] 使用dp和dq恢复密钥")
            
            # dp = d mod (p-1), dq = d mod (q-1)
            # 我们知道 ed ≡ 1 (mod φ(n))
            # 对于每个可能的k1, k2，我们有:
            # e*dp = 1 + k1*(p-1)
            # e*dq = 1 + k2*(q-1)
            
            for k1 in range(1, e):
                if (e * dp - 1) % k1 != 0:
                    continue
                
                p_minus_1 = (e * dp - 1) // k1
                p = p_minus_1 + 1
                
                if n % p == 0:
                    q = n // p
                    print(f"[+] 通过dp恢复成功!")
                    print(f"p = {p}")
                    print(f"q = {q}")
                    
                    # 计算完整的d
                    phi_n = (p - 1) * (q - 1)
                    d = gmpy2.invert(e, phi_n)
                    return d, p, q
        
        print(f"[-] 低私钥指数攻击失败")
        return None, None, None
    
    @staticmethod
    def partial_key_exposure_attack(n, e, partial_d_bits, known_bits_position):
        """部分密钥泄露攻击"""
        print(f"[*] 尝试部分密钥泄露攻击")
        print(f"[*] 已知位数: {len(partial_d_bits)}, 位置: {known_bits_position}")
        
        # 这是一个简化版本，实际实现会更复杂
        # 在真实CTF中，可能需要使用格攻击或其他高级技术
        
        print(f"[-] 部分密钥泄露攻击需要更高级的实现")
        return None
    
    @staticmethod
    def fermat_factorization_attack(n):
        """费马分解攻击 - 当p和q接近时"""
        print(f"[*] 尝试费马分解攻击")
        
        a = gmpy2.isqrt(n) + 1
        
        for i in range(10000000):  # 限制迭代次数
            b_squared = a * a - n
            b = gmpy2.isqrt(b_squared)
            
            if b * b == b_squared:
                p = a - b
                q = a + b
                if p * q == n and p > 1 and q > 1:
                    print(f"[+] 费马分解成功!")
                    print(f"p = {p}")
                    print(f"q = {q}")
                    return p, q
            
            a += 1
            
            if i % 1000000 == 0:
                print(f"[*] 费马分解进度: {i}/10000000")
        
        print(f"[-] 费马分解失败")
        return None, None

def demo():
    """演示各种攻击方法"""
    print("=== RSA攻击方法演示 ===")
    
    # 小指数攻击示例
    print("\n1. 小指数攻击示例:")
    n = 12345678901234567890
    e = 3
    m_original = 12345
    c = pow(m_original, e, n)
    result = RSAAttacks.small_e_attack(c, n, e)
    if result:
        m_recovered = bytes_to_long(result)
        print(f"原消息: {m_original}, 恢复消息: {m_recovered}")
    
    print("\n2. Wiener攻击示例:")
    # 使用一个已知的脆弱密钥
    n = 8927392739273927392739273927392739273927392739273927
    e = 17993
    result = RSAAttacks.wiener_attack(n, e)
    if result[0]:
        print(f"攻击成功: d={result[0]}")

if __name__ == "__main__":
    demo()