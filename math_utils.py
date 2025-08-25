#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数学工具模块
替代gmpy2，提供相同的功能但使用Python内置函数
"""

import math

# 尝试导入gmpy2，如果失败则使用内置实现
try:
    import gmpy2
    HAS_GMPY2 = True
    print("✅ 使用gmpy2提供的高性能数学函数")
    
    def gcd(a, b):
        return int(gmpy2.gcd(a, b))
    
    def isqrt(n):
        return int(gmpy2.isqrt(n))
    
    def powmod(base, exp, mod):
        return int(gmpy2.powmod(base, exp, mod))
    
    def iroot(n, k):
        result, is_exact = gmpy2.iroot(n, k)
        return int(result), is_exact
    
    def invert(a, m):
        return int(gmpy2.invert(a, m))
    
    def gcdext(a, b):
        g, s, t = gmpy2.gcdext(a, b)
        return int(g), int(s), int(t)

except ImportError:
    HAS_GMPY2 = False
    print("⚠️ gmpy2不可用，使用Python内置函数（较慢但功能完整）")
    
    def gcd(a, b):
        """最大公约数"""
        return math.gcd(a, b)
    
    def isqrt(n):
        """整数平方根"""
        if hasattr(math, 'isqrt'):
            return math.isqrt(n)
        
        # 手动实现整数平方根
        if n < 0:
            raise ValueError("isqrt() argument must be nonnegative")
        if n == 0:
            return 0
        x = n
        y = (x + 1) // 2
        while y < x:
            x = y
            y = (x + n // x) // 2
        return x
    
    def powmod(base, exp, mod):
        """模幂运算"""
        return pow(base, exp, mod)
    
    def iroot(n, k):
        """k次方根"""
        if k == 1:
            return n, True
        if k == 2:
            root = isqrt(n)
            return root, root * root == n
        
        # 牛顿法计算k次方根
        if n < 0:
            raise ValueError("iroot() argument must be nonnegative")
        if n == 0:
            return 0, True
        if n == 1:
            return 1, True
        
        # 初始估计
        x = int(n ** (1.0 / k))
        
        # 使用牛顿法迭代
        for _ in range(100):  # 限制迭代次数
            x_new = ((k - 1) * x + n // (x ** (k - 1))) // k
            if x_new >= x:
                break
            x = x_new
        
        # 检查精度
        if x ** k == n:
            return x, True
        elif (x + 1) ** k == n:
            return x + 1, True
        else:
            return x, False
    
    def invert(a, m):
        """模逆元"""
        def extended_gcd(a, b):
            if a == 0:
                return b, 0, 1
            gcd, x1, y1 = extended_gcd(b % a, a)
            x = y1 - (b // a) * x1
            y = x1
            return gcd, x, y
        
        gcd, x, _ = extended_gcd(a % m, m)
        if gcd != 1:
            raise ValueError("模逆元不存在")
        return (x % m + m) % m
    
    def gcdext(a, b):
        """扩展欧几里得算法"""
        def extended_gcd(a, b):
            if a == 0:
                return b, 0, 1
            gcd, x1, y1 = extended_gcd(b % a, a)
            x = y1 - (b // a) * x1
            y = x1
            return gcd, x, y
        
        return extended_gcd(a, b)

# 中国剩余定理
def chinese_remainder_theorem(remainders, moduli):
    """中国剩余定理"""
    if len(remainders) != len(moduli):
        raise ValueError("余数和模数的数量必须相等")
    
    # 检查模数是否两两互质
    for i in range(len(moduli)):
        for j in range(i + 1, len(moduli)):
            if gcd(moduli[i], moduli[j]) != 1:
                raise ValueError("模数必须两两互质")
    
    total = 0
    prod = 1
    for m in moduli:
        prod *= m
    
    for remainder, mod in zip(remainders, moduli):
        p = prod // mod
        total += remainder * p * invert(p, mod)
    
    return total % prod

# 费马分解
def fermat_factorization(n, max_iterations=10000):
    """费马分解法"""
    if n % 2 == 0:
        return 2, n // 2
    
    a = isqrt(n) + 1
    b_squared = a * a - n
    
    for _ in range(max_iterations):
        b = isqrt(b_squared)
        if b * b == b_squared:
            p = a + b
            q = a - b
            if p * q == n and p > 1 and q > 1:
                return max(p, q), min(p, q)
        a += 1
        b_squared = a * a - n
    
    return None, None

# Pollard's rho算法
def pollard_rho(n, max_iterations=1000000):
    """Pollard's rho因数分解算法"""
    if n % 2 == 0:
        return 2
    
    def f(x):
        return (x * x + 1) % n
    
    x = 2
    y = 2
    d = 1
    
    for _ in range(max_iterations):
        if d == 1:
            x = f(x)
            y = f(f(y))
            d = gcd(abs(x - y), n)
        else:
            break
    
    if d != n and d != 1:
        return d
    return None