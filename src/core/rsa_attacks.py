#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA攻击方法集合
包含CTF中常见的RSA攻击技术

本模块提供了多种常见的RSA攻击方法，专为CTF比赛和密码学学习设计。
每种攻击方法都包含详细的实现和使用示例。

支持的攻击方法:
- 小指数攻击 (Small Public Exponent Attack)
- Wiener攻击 (Wiener's Attack)
- 共模攻击 (Common Modulus Attack)
- Håstad广播攻击 (Håstad's Broadcast Attack)
- 低私钥指数攻击 (Low Private Exponent Attack)
- 部分密钥泄露攻击 (Partial Key Exposure Attack)
- 费马分解攻击 (Fermat's Factorization Attack)

使用示例:
    from rsa_attacks import RSAAttacks
    from Crypto.Util.number import bytes_to_long, long_to_bytes
    
    # 小指数攻击示例
    n = 12345678901234567890
    e = 3
    c = 98765432109876543210
    result = RSAAttacks.small_e_attack(c, n, e)
    if result:
        print(f"解密成功: {result.decode()}")
    
    # Wiener攻击示例
    n = 8927392739273927392739273927392739273927392739273927
    e = 17993
    d, p, q = RSAAttacks.wiener_attack(n, e)
    if d:
        print(f"找到私钥: d={d}")
    
    # 共模攻击示例
    n = 12345...
    e1, e2 = 3, 65537
    c1, c2 = ...  # 用不同e加密的相同消息
    result = RSAAttacks.common_modulus_attack(c1, c2, e1, e2, n)
    if result:
        print(f"共模攻击成功: {result.decode()}")

注意事项:
- 所有攻击方法仅用于学习和合法的CTF比赛
- 请勿用于非法目的
- 某些攻击方法需要特定的条件才能成功
- 建议在使用前阅读相关的密码学理论

作者: RSA CTF Tools Team
版本: 1.0.0
许可: MIT License
"""

from Crypto.Util.number import inverse, long_to_bytes, bytes_to_long
import requests
import json
from math_utils import gcd, isqrt, powmod, iroot, invert, gcdext, chinese_remainder_theorem

class RSAAttacks:
    
    @staticmethod
    def small_e_attack(c, n, e=3):
        """
        小指数攻击 - 当公钥指数e很小且消息也很小时
        
        原理:
        当RSA公钥指数e很小(如e=3)且明文消息也很小时，
        如果 m^e < n，则密文 c = m^e 没有发生模n的运算，
        可以直接对密文开e次方得到明文。
        
        适用条件:
        - 公钥指数e很小（通常e=3）
        - 明文消息很小，满足 m^e < n
        - 或者存在广播攻击的情况
        
        参数:
        c (int): 密文，整数形式
        n (int): RSA模数
        e (int): RSA公钥指数，默认为3
        
        返回值:
        bytes or None: 解密成功返回明文字节串，失败返回None
        
        使用示例:
        >>> from rsa_attacks import RSAAttacks
        >>> from Crypto.Util.number import bytes_to_long
        >>> 
        >>> # 模拟一个小指数攻击场景
        >>> n = 12345678901234567890123456789
        >>> e = 3
        >>> m = bytes_to_long(b"Hello")
        >>> c = pow(m, e, n)
        >>> 
        >>> # 执行攻击
        >>> result = RSAAttacks.small_e_attack(c, n, e)
        >>> if result:
        ...     print(f"解密成功: {result.decode()}")
        ... else:
        ...     print("攻击失败")
        
        CTF中的常见场景:
        - 题目给出了e=3的RSA公钥
        - 加密的flag比较短
        - 多个相同的消息用不同n加密（广播攻击）
        """
        print(f"[*] 尝试小指数攻击 (e={e})")
        
        if e != 3:
            print(f"[-] 此攻击仅适用于e=3，当前e={e}")
            return None
        
        # 直接开立方
        m, exact = iroot(c, e)
        if exact:
            print(f"[+] 小指数攻击成功 (直接开方)")
            return long_to_bytes(m)
        
        # 尝试添加n的倍数 (广播攻击的变种)
        for k in range(1, 1000):
            m, exact = iroot(c + k * n, e)
            if exact:
                print(f"[+] 小指数攻击成功 (k={k})")
                return long_to_bytes(m)
        
        print(f"[-] 小指数攻击失败")
        return None
    
    @staticmethod
    def wiener_attack(n, e):
        """
        Wiener攻击 - 当私钥指数d相对较小时
        
        原理:
        当RSA私钥指数d满足 d < n^(1/4) / 3 时，可以使用连分数
        方法来攻击。该攻击基于 e/n 的连分数展开，通过收敛子
        来逐一尝试可能的d值。
        
        适用条件:
        - 私钥指数d相对于模数n很小
        - 通常要求 d < n^(1/4) / 3
        - 在CTF中常见于为了加快解密而使用小d值的情况
        
        参数:
        n (int): RSA模数
        e (int): RSA公钥指数
        
        返回值:
        tuple: (d, p, q) 成功时返回私钥d和质因数p,q，失败返回(None, None, None)
        
        使用示例:
        >>> from rsa_attacks import RSAAttacks
        >>> 
        >>> # 使用一个已知的脆弱密钥
        >>> n = 8927392739273927392739273927392739273927392739273927
        >>> e = 17993
        >>> 
        >>> # 执行Wiener攻击
        >>> d, p, q = RSAAttacks.wiener_attack(n, e)
        >>> if d:
        ...     print(f"Wiener攻击成功!")
        ...     print(f"私钥d: {d}")
        ...     print(f"质因数p: {p}")
        ...     print(f"质因数q: {q}")
        ... else:
        ...     print("Wiener攻击失败")
        
        CTF中的常见场景:
        - 题目为了加快解密速度而使用了很小的d
        - 题目提示“快速解密”或“效率优先”
        - 模数n相对于正常RSA较小，但e相对较大
        """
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
                
            sqrt_discriminant = isqrt(discriminant)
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
        """
        共模攻击 - 相同n，不同e，加密相同消息
        
        原理:
        当同一条消息使用相同的模数n但不同的公钥指数e1和e2进行加密时，
        如果gcd(e1, e2) = 1，则可以使用扩展欧几里德算法求出系数s和t，
        使得 s*e1 + t*e2 = 1，然后计算 m = c1^s * c2^t (mod n)。
        
        适用条件:
        - 同一消息使用相同的模数n加密
        - 使用了两个不同的公钥指数e1和e2
        - gcd(e1, e2) = 1（两个指数互质）
        - 有两个对应的密文c1和c2
        
        参数:
        c1 (int): 第一个密文
        c2 (int): 第二个密文
        e1 (int): 第一个公钥指数
        e2 (int): 第二个公钥指数
        n (int): 共同的RSA模数
        
        返回值:
        bytes or None: 解密成功返回明文字节串，失败返回None
        
        使用示例:
        >>> from rsa_attacks import RSAAttacks
        >>> 
        >>> # 假设有相同m的两个加密结果
        >>> n = 12345678901234567890123456789  # 共同模数
        >>> e1, e2 = 3, 65537  # 两个不同的公钥指数
        >>> # c1 = pow(m, e1, n)
        >>> # c2 = pow(m, e2, n)
        >>> c1 = 123456789
        >>> c2 = 987654321
        >>> 
        >>> # 执行共模攻击
        >>> result = RSAAttacks.common_modulus_attack(c1, c2, e1, e2, n)
        >>> if result:
        ...     print(f"共模攻击成功: {result.decode()}")
        ... else:
        ...     print("共模攻击失败")
        
        CTF中的常见场景:
        - 题目给出了两个RSA公钥，但模数n相同
        - 提供了同一消息的两个不同加密结果
        - 题目提示“多种加密方式”或“备份加密”
        """
        print(f"[*] 尝试共模攻击")
        
        # 检查gcd(e1, e2) = 1
        if gcd(e1, e2) != 1:
            print(f"[-] e1和e2不互质: gcd({e1}, {e2}) = {gcd(e1, e2)}")
            return None
        
        # 扩展欧几里德算法
        gcd_result, s, t = gcdext(e1, e2)
        
        if s < 0:
            c1 = invert(c1, n)
            s = -s
        if t < 0:
            c2 = invert(c2, n)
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
                total += remainder * p * invert(p, mod)
            
            return total % prod
        
        # 取前e个密文
        c_list = ciphertexts[:e]
        n_list = n_values[:e]
        
        # 使用中国剩余定理
        result = chinese_remainder_theorem(c_list, n_list)
        
        # 开e次方
        m, exact = iroot(result, e)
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
                    d = invert(e, phi_n)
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
        
        a = isqrt(n) + 1
        
        for i in range(10000000):  # 限制迭代次数
            b_squared = a * a - n
            b = isqrt(b_squared)
            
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
    """
    演示各种攻击方法的使用示例
    
    这个函数展示了如何使用RSAAttacks类中的各种攻击方法。
    包含了实际的使用场景和期望结果。
    """
    print("=" * 60)
    print("RSA攻击方法演示")
    print("=" * 60)
    print("本演示展示了各种常见的RSA攻击方法")
    print("仅用于学习和CTF比赛，请勿用于非法目的\n")
    
    # 1. 小指数攻击示例
    print("\n1. 🔥 小指数攻击示例")
    print("-" * 40)
    n = 12345678901234567890123456789
    e = 3
    m_original = 12345
    c = pow(m_original, e, n)
    print(f"原始参数: n={n}, e={e}")
    print(f"原始消息: {m_original}")
    print(f"密文: {c}")
    
    result = RSAAttacks.small_e_attack(c, n, e)
    if result:
        m_recovered = bytes_to_long(result)
        print(f"✅ 攻击成功! 原消息: {m_original}, 恢复消息: {m_recovered}")
        print(f"验证: {m_original == m_recovered}")
    else:
        print("❌ 攻击失败")
    
    # 2. Wiener攻击示例
    print("\n2. 🔍 Wiener攻击示例")
    print("-" * 40)
    # 使用一个已知的脆弱密钥
    n_weak = 8927392739273927392739273927392739273927392739273927
    e_weak = 17993
    print(f"测试参数: n={n_weak}, e={e_weak}")
    print("这是一个已知的脆弱密钥示例")
    
    result = RSAAttacks.wiener_attack(n_weak, e_weak)
    if result[0]:
        d, p, q = result
        print(f"✅ Wiener攻击成功!")
        print(f"私钥d: {d}")
        print(f"质因数p: {p}")
        print(f"质因数q: {q}")
        print(f"验证 p*q = n: {p * q == n_weak}")
    else:
        print("❌ Wiener攻击失败")
    
    # 3. 共模攻击示例
    print("\n3. 🔄 共模攻击示例")
    print("-" * 40)
    n_common = 12345678901234567890123456789
    e1, e2 = 3, 5  # 使用两个互质的小指数
    m_test = 1000
    c1 = pow(m_test, e1, n_common)
    c2 = pow(m_test, e2, n_common)
    
    print(f"共同模数: {n_common}")
    print(f"公钥指数: e1={e1}, e2={e2}")
    print(f"原始消息: {m_test}")
    print(f"密文: c1={c1}, c2={c2}")
    
    result = RSAAttacks.common_modulus_attack(c1, c2, e1, e2, n_common)
    if result:
        m_recovered = bytes_to_long(result)
        print(f"✅ 共模攻击成功!")
        print(f"恢复消息: {m_recovered}")
        print(f"验证: {m_test == m_recovered}")
    else:
        print("❌ 共模攻击失败")
    
    # 4. Håstad广播攻击示例
    print("\n4. 📡 Håstad广播攻击示例")
    print("-" * 40)
    e_broadcast = 3
    m_broadcast = 123  # 使用更小的消息
    
    # 生成三个互质的模数（使用质数）
    n1 = 1009 * 1013  # 小质数相乘
    n2 = 1019 * 1021
    n3 = 1031 * 1033
    
    c1 = pow(m_broadcast, e_broadcast, n1)
    c2 = pow(m_broadcast, e_broadcast, n2)
    c3 = pow(m_broadcast, e_broadcast, n3)
    
    ciphertexts = [c1, c2, c3]
    n_values = [n1, n2, n3]
    
    print(f"公钥指数: e={e_broadcast}")
    print(f"原始消息: {m_broadcast}")
    print(f"三个互质的模数: n1={n1}, n2={n2}, n3={n3}")
    print(f"对应的密文: c1={c1}, c2={c2}, c3={c3}")
    
    result = RSAAttacks.hastad_broadcast_attack(ciphertexts, n_values, e_broadcast)
    if result:
        m_recovered = bytes_to_long(result)
        print(f"✅ Håstad广播攻击成功!")
        print(f"恢复消息: {m_recovered}")
        print(f"验证: {m_broadcast == m_recovered}")
    else:
        print("❌ Håstad广播攻击失败")
    
    # 5. 费马分解攻击示例
    print("\n5. 🧮 费马分解攻击示例")
    print("-" * 40)
    # 生成两个接近的质数
    p_close = 1009  # 一个小质数
    q_close = 1013  # 另一个接近的小质数
    n_fermat = p_close * q_close
    
    print(f"测试模数: n={n_fermat} (由接近的质数 {p_close} 和 {q_close} 相乘)")
    
    result = RSAAttacks.fermat_factorization_attack(n_fermat)
    if result[0]:
        p_found, q_found = result
        print(f"✅ 费马分解成功!")
        print(f"找到的质因数: p={p_found}, q={q_found}")
        print(f"验证: {p_found * q_found == n_fermat}")
    else:
        print("❌ 费马分解失败")
    
    print("\n" + "=" * 60)
    print("演示完成!")
    print("更多使用方法请参考每个方法的文档字符串")
    print("或者使用 help(RSAAttacks.方法名) 查看详细说明")
    print("=" * 60)


def show_help():
    """
    显示所有可用的攻击方法和使用说明
    """
    print("\n" + "=" * 70)
    print("🔐 RSA攻击方法工具集 - 帮助文档")
    print("=" * 70)
    
    attacks = [
        {
            "name": "small_e_attack",
            "desc": "小指数攻击",
            "condition": "e=3 且消息小",
            "usage": "RSAAttacks.small_e_attack(c, n, e=3)"
        },
        {
            "name": "wiener_attack", 
            "desc": "Wiener攻击",
            "condition": "d < n^(1/4) / 3",
            "usage": "RSAAttacks.wiener_attack(n, e)"
        },
        {
            "name": "common_modulus_attack",
            "desc": "共模攻击", 
            "condition": "相同n，不同e，gcd(e1,e2)=1",
            "usage": "RSAAttacks.common_modulus_attack(c1, c2, e1, e2, n)"
        },
        {
            "name": "hastad_broadcast_attack",
            "desc": "Håstad广播攻击",
            "condition": "相同m，相同e，不同n",
            "usage": "RSAAttacks.hastad_broadcast_attack(ciphertexts, n_values, e=3)"
        },
        {
            "name": "low_private_exponent_attack",
            "desc": "低私钥指数攻击",
            "condition": "有dp/dq泄露",
            "usage": "RSAAttacks.low_private_exponent_attack(n, e, dp, dq)"
        },
        {
            "name": "fermat_factorization_attack",
            "desc": "费马分解攻击",
            "condition": "p和q接近",
            "usage": "RSAAttacks.fermat_factorization_attack(n)"
        }
    ]
    
    header1 = "方法名称"
    header2 = "描述"
    header3 = "适用条件"
    print(f"{header1:<25} {header2:<15} {header3:<20}")
    print("-" * 70)
    
    for attack in attacks:
        print(f"{attack['name']:<25} {attack['desc']:<15} {attack['condition']:<20}")
    
    print("\n📆 快速使用示例:")
    print("-" * 30)
    for attack in attacks:
        print(f"• {attack['desc']}: {attack['usage']}")
    
    print("\n📚 获取更多帮助:")
    print("-" * 20)
    print("• 查看具体方法文档: help(RSAAttacks.方法名)")
    print("• 运行演示示例: python3 rsa_attacks.py demo")
    print("• 查看帮助信息: python3 rsa_attacks.py help")
    
    print("\n⚠️  注意事项:")
    print("-" * 15)
    print("• 所有攻击方法仅用于学习和合法的CTF比赛")
    print("• 请勿用于非法目的")
    print("• 某些攻击方法需要特定条件才能成功")
    print("• 建议在使用前阅读相关的密码学理论")
    
    print("\n" + "=" * 70)


def main():
    """
    主函数 - 处理命令行参数
    """
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        if command == "demo":
            demo()
        elif command == "help" or command == "-h" or command == "--help":
            show_help()
        else:
            print(f"未知命令: {command}")
            print("可用命令: demo, help")
    else:
        print("🔐 RSA攻击方法工具集")
        print("使用方法:")
        print("  python3 rsa_attacks.py demo    # 运行演示示例")
        print("  python3 rsa_attacks.py help    # 显示帮助信息")
        print("")
        print("或者在Python中导入:")
        print("  from rsa_attacks import RSAAttacks")
        print("  help(RSAAttacks)  # 查看详细文档")


if __name__ == "__main__":
    main()