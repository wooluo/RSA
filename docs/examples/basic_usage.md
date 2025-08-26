# 💡 使用示例

## 基础示例

### 1. 简单的RSA分解
```python
#!/usr/bin/env python3
from src.core.attacks import RSAAttacks

# 创建攻击实例
attacks = RSAAttacks()

# 分解一个小的合数
n = 77
p, q = attacks.factor_n(n)

if p and q:
    print(f"成功分解 {n} = {p} × {q}")
else:
    print(f"分解 {n} 失败")
```

### 2. RSA密钥生成
```python
from src.core.rsatool import RSA

# 从质因数生成RSA密钥
rsa_key = RSA(p=61, q=53, e=17)

print(f"模数 n = {rsa_key.n}")
print(f"公钥 e = {rsa_key.e}")
print(f"私钥 d = {rsa_key.d}")

# 导出PEM格式
pem_key = rsa_key.to_pem()
print("PEM格式密钥:")
print(pem_key.decode())
```

### 3. 批量测试
```python
import time
from src.core.attacks import RSAAttacks

def batch_factor_test():
    """批量因数分解测试"""
    attacks = RSAAttacks()
    
    test_cases = [
        15,    # 3 × 5
        77,    # 7 × 11  
        3233,  # 53 × 61
        10403  # 101 × 103
    ]
    
    for n in test_cases:
        start_time = time.time()
        p, q = attacks.factor_n(n)
        end_time = time.time()
        
        if p and q:
            print(f"{n} = {p} × {q} (耗时: {end_time-start_time:.3f}s)")
        else:
            print(f"{n} 分解失败")

if __name__ == "__main__":
    batch_factor_test()
```

## 高级示例

### CTF题目解决流程
```python
def solve_rsa_ctf(n, e, c):
    """解决RSA CTF题目的通用流程"""
    attacks = RSAAttacks()
    
    print(f"🎯 开始分析RSA题目")
    print(f"n = {n}")
    print(f"e = {e}")
    print(f"c = {c}")
    
    # 1. 尝试因数分解
    print("\n🔍 尝试因数分解...")
    p, q = attacks.factor_n(n)
    
    if p and q:
        print(f"✅ 分解成功: {p} × {q}")
        
        # 计算私钥
        phi = (p - 1) * (q - 1)
        d = pow(e, -1, phi)
        
        # 解密
        m = pow(c, d, n)
        
        # 尝试转换为ASCII
        try:
            flag = bytes.fromhex(hex(m)[2:]).decode()
            print(f"🚩 Flag: {flag}")
        except:
            print(f"🔢 明文数值: {m}")
        
        return m
    
    # 2. 尝试Wiener攻击
    print("\n🔍 尝试Wiener攻击...")
    d = attacks.wiener_attack(n, e)
    
    if d:
        print(f"✅ Wiener攻击成功，d = {d}")
        m = pow(c, d, n)
        return m
    
    # 3. 尝试小公钥指数攻击
    if e <= 3:
        print("\n🔍 尝试小公钥指数攻击...")
        m = attacks.small_e_attack(n, e, c)
        if m:
            print(f"✅ 小e攻击成功")
            return m
    
    print("❌ 所有攻击方法都失败了")
    return None
```
