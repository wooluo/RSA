# 🔧 核心API文档

## RSAAttacks类

RSA攻击方法集合

### 主要方法

#### `factor_n(n)`
因数分解模数n

**参数**:
- `n` (int): 要分解的合数

**返回**:
- `tuple`: (p, q) 素因数对，失败时返回 (None, None)

**示例**:
```python
from src.core.attacks import RSAAttacks

attacks = RSAAttacks()
p, q = attacks.factor_n(77)
print(f"77 = {p} × {q}")  # 77 = 7 × 11
```

#### `wiener_attack(n, e)`
Wiener攻击

**参数**:
- `n` (int): RSA模数
- `e` (int): 公钥指数

**返回**:
- `int`: 私钥指数d，失败时返回None

## FactorTool类

专门的因数分解工具

### 主要方法

#### `trial_division(n, limit=None)`
试除法分解

#### `pollard_rho(n)`
Pollard's rho算法

#### `fermat_factorization(n)`
费马分解法
