#!/bin/bash

# RSA CTF工具集一键启动脚本

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "检查依赖..."
if [ -f "requirements.txt" ]; then
    pip install -q -r requirements.txt
else
    # 备用安装方式
    pip install -q pycryptodome gmpy2 rsa requests
fi

echo "=========================================="
echo "RSA CTF工具集"
echo "=========================================="
echo ""
echo "可用工具:"
echo "1. quick_rsa.py     - 快速RSA解密"
echo "2. rsa_ctf_tool.py  - 完整RSA工具集"
echo "3. factor_tool.py   - 因数分解工具"
echo "4. rsa_attacks.py   - RSA攻击方法"
echo "5. examples.py      - 使用示例"
echo ""
echo "常用命令:"
echo "python3 quick_rsa.py key.pub flag.b64"
echo "python3 factor_tool.py <n>"
echo "python3 rsa_ctf_tool.py -k key.pub -c flag.b64"
echo ""

# 如果有参数，直接执行
if [ $# -gt 0 ]; then
    echo "执行: $@"
    echo "----------------------------------------"
    python3 "$@"
else
    echo "请选择要运行的工具，或直接使用: ./run.sh <工具名> <参数>"
    echo ""
    echo "测试工具 (输入 t):"
    echo "运行示例 (输入 e):"
    echo "退出 (输入 q):"
    echo ""
    
    while true; do
        read -p "请选择: " choice
        case $choice in
            t|T)
                echo "运行测试..."
                python3 test_rsa.py
                break
                ;;
            e|E)
                echo "运行示例..."
                python3 examples.py
                break
                ;;
            q|Q)
                echo "退出"
                break
                ;;
            *)
                echo "无效选择，请重新输入"
                ;;
        esac
    done
fi