# 🚀 快速入门指南

## 安装和运行

### 1. 克隆项目
```bash
git clone <项目地址>
cd RSA
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 运行GUI
```bash
python src/gui/rsa_gui.py
```

## 基本使用

### 1. 因数分解
```python
from src.core.attacks import RSAAttacks

attacks = RSAAttacks()
p, q = attacks.factor_n(77)
print(f"因数: {p}, {q}")
```

### 2. RSA密钥恢复
```python
from src.core.rsatool import RSA

# 从p,q生成密钥
rsa_key = RSA(p=61, q=53, e=17)
print(f"私钥: {rsa_key.d}")
```

### 3. 攻击方法
```python
# Wiener攻击
d = attacks.wiener_attack(n, e)

# 小公钥指数攻击
plaintext = attacks.small_e_attack(n, e, c)
```

## 常见问题

### Q: 如何添加新的攻击方法？
A: 在 `src/core/attacks.py` 中添加新方法，并更新GUI界面。

### Q: 如何运行测试？
A: 使用 `pytest tests/` 命令运行所有测试。
