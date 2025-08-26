#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA因数分解工具
支持多种分解方法，适用于CTF比赛
"""

import requests
import json
import time
import random
from math_utils import gcd, isqrt

class FactorTool:
    
    @staticmethod
    def factorize_online(n):
        """在线分解方法（包装factordb_query）"""
        return FactorTool.factordb_query(n)
    
    @staticmethod
    def factordb_query(n):
        """使用FactorDB在线查询"""
        print(f"[*] 查询FactorDB...")
        try:
            url = f"http://factordb.com/api?query={n}"
            response = requests.get(url, timeout=15)
            data = response.json()
            
            print(f"[*] FactorDB状态: {data.get('status', 'Unknown')}")
            
            if data['status'] == 'FF':  # Fully Factored
                factors = [int(f[0]) for f in data['factors']]
                print(f"[+] 找到因数: {factors}")
                
                if len(factors) == 2:
                    return factors[0], factors[1]
                elif len(factors) > 2:
                    # 如果有多个因数，尝试组合成两个大因数
                    import math
                    mid = len(factors) // 2
                    p = 1
                    q = 1
                    for i in range(mid):
                        p *= factors[i]
                    for i in range(mid, len(factors)):
                        q *= factors[i]
                    return p, q
            
            elif data['status'] == 'CF':  # Composite, Factoring
                print(f"[*] FactorDB正在分解中...")
                
            elif data['status'] == 'C':   # Composite
                print(f"[*] 已知是合数但未分解")
                
        except Exception as e:
            print(f"[-] FactorDB查询失败: {e}")
        
        return None, None
    
    @staticmethod
    def trial_division(n, limit=1000000):
        """试除法"""
        print(f"[*] 试除法分解 (限制: {limit})...")
        
        if n % 2 == 0:
            return 2, n // 2
            
        for i in range(3, min(int(n**0.5) + 1, limit), 2):
            if n % i == 0:
                print(f"[+] 试除法成功: {i} × {n//i}")
                return i, n // i
                
        print(f"[-] 试除法在限制 {limit} 内未找到因数")
        return None, None
    
    @staticmethod
    def pollard_rho(n, max_iterations=1000000):
        """Pollard's rho算法"""
        print(f"[*] Pollard's rho算法...")
        
        if n % 2 == 0:
            return 2, n // 2
            
        def f(x):
            return (x * x + 1) % n
            
        x = 2
        y = 2
        d = 1
        
        iterations = 0
        while d == 1 and iterations < max_iterations:
            x = f(x)
            y = f(f(y))
            d = gcd(abs(x - y), n)
            iterations += 1
            
            if iterations % 100000 == 0:
                print(f"[*] Pollard's rho进度: {iterations}/{max_iterations}")
        
        if d != 1 and d != n:
            print(f"[+] Pollard's rho成功: {d} × {n//d}")
            return d, n // d
        
        print(f"[-] Pollard's rho失败")
        return None, None
    
    @staticmethod
    def fermat_factorization(n, max_iterations=1000000):
        """费马分解法"""
        print(f"[*] 费马分解法...")
        
        a = isqrt(n)
        if a * a == n:
            return a, a
            
        iterations = 0
        while iterations < max_iterations:
            a += 1
            b_squared = a * a - n
            b = isqrt(b_squared)
            
            if b * b == b_squared:
                p = a - b
                q = a + b
                if p * q == n:
                    print(f"[+] 费马分解成功: {p} × {q}")
                    return int(p), int(q)
            
            iterations += 1
            if iterations % 100000 == 0:
                print(f"[*] 费马分解进度: {iterations}/{max_iterations}")
        
        print(f"[-] 费马分解失败")
        return None, None
    
    @staticmethod
    def small_factors_check(n):
        """检查小因数"""
        print(f"[*] 检查小因数...")
        
        small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
        
        for p in small_primes:
            if n % p == 0:
                q = n // p
                print(f"[+] 找到小因数: {p} × {q}")
                return p, q
        
        return None, None
    
    @staticmethod
    def factor_n(n):
        """综合分解方法"""
        print(f"[*] 开始分解 n = {n}")
        print(f"[*] n的位数: {n.bit_length()}")
        
        # 1. 检查小因数
        p, q = FactorTool.small_factors_check(n)
        if p and q:
            return p, q
        
        # 2. 在线查询
        p, q = FactorTool.factordb_query(n)
        if p and q:
            return p, q
        
        # 3. 试除法
        p, q = FactorTool.trial_division(n)
        if p and q:
            return p, q
        
        # 4. Pollard's rho
        p, q = FactorTool.pollard_rho(n)
        if p and q:
            return p, q
        
        # 5. 费马分解法 (当p和q接近时效果好)
        p, q = FactorTool.fermat_factorization(n)
        if p and q:
            return p, q
        
        print(f"[-] 所有分解方法都失败了")
        return None, None

def main():
    import sys
    
    if len(sys.argv) != 2:
        print("用法: python3 factor_tool.py <n>")
        print("示例: python3 factor_tool.py 833810193564967701912362955539789451139872863794534923259743419423089229206473091408403560311191545764221310666338878019")
        return
    
    try:
        n = int(sys.argv[1])
    except ValueError:
        print("[-] 请输入有效的整数")
        return
    
    start_time = time.time()
    p, q = FactorTool.factor_n(n)
    end_time = time.time()
    
    if p and q:
        print(f"\n" + "="*60)
        print(f"分解成功!")
        print(f"p = {p}")
        print(f"q = {q}")
        print(f"验证: p × q = {p * q}")
        print(f"正确: {p * q == n}")
        print(f"用时: {end_time - start_time:.2f}秒")
        print("="*60)
    else:
        print(f"\n[-] 分解失败，用时: {end_time - start_time:.2f}秒")

if __name__ == "__main__":
    main()