#!/usr/bin/env python3
import base64
import argparse
import random
import sys
import textwrap
import math

# 导入数学工具模块，优先使用gmpy2，其次使用自定义math_utils
try:
    import gmpy2
except ImportError:
    # 如果gmpy2不可用，使用math_utils模块
    try:
        from math_utils import (
            gcd, isqrt, powmod, iroot, invert, gcdext,
            HAS_GMPY2
        )
        # 创建一个伪gmpy2模块对象
        class FakeGMPY2:
            @staticmethod
            def gcd(a, b):
                return gcd(a, b)
            
            @staticmethod
            def isqrt(n):
                return isqrt(n)
            
            @staticmethod
            def powmod(base, exp, mod):
                return powmod(base, exp, mod)
            
            @staticmethod
            def iroot(n, k):
                return iroot(n, k)
            
            @staticmethod
            def invert(a, m):
                return invert(a, m)
            
            @staticmethod
            def gcdext(a, b):
                return gcdext(a, b)
            
            @staticmethod
            def is_prime(n):
                # 简化的质数检测
                if n < 2:
                    return False
                if n == 2:
                    return True
                if n % 2 == 0:
                    return False
                for i in range(3, int(n**0.5) + 1, 2):
                    if n % i == 0:
                        return False
                return True
            
            @staticmethod
            def mpz(n):
                return int(n)
        
        gmpy2 = FakeGMPY2()
        print("⚠️ 使用math_utils作为gmpy2的替代")
    except ImportError:
        raise ImportError("需要gmpy2或math_utils模块")

from pyasn1.codec.der import encoder
from pyasn1.type.univ import Sequence, Integer

PEM_TEMPLATE = (
    '-----BEGIN RSA PRIVATE KEY-----\n'
    '%s\n'
    '-----END RSA PRIVATE KEY-----\n'
)

DEFAULT_EXP = 65537


def factor_modulus(n, d, e):
    """
    Efficiently recover non-trivial factors of n

    See: Handbook of Applied Cryptography
    8.2.2 Security of RSA -> (i) Relation to factoring (p.287)

    http://www.cacr.math.uwaterloo.ca/hac/
    """
    t = e * d - 1
    s = 0

    if d <= 1 or e <= 1:
        raise ValueError("d, e can't be <=1")

    if 17 != gmpy2.powmod(17, e * d, n):
        raise ValueError("n, d, e don't match")

    while True:
        quotient, remainder = divmod(t, 2)

        if remainder != 0:
            break

        s += 1
        t = quotient

    found = False

    tries = 0
    while not found:
        tries += 1
        if tries >= 1000:
            raise ValueError("Factorization/d: no success after 1000 tries")
        i = 1
        a = random.randint(1, n - 1)

        while i <= s and not found:
            c1 = pow(a, pow(2, i - 1, n) * t, n)
            c2 = pow(a, pow(2, i, n) * t, n)

            found = c1 != 1 and c1 != (-1 % n) and c2 == 1

            i += 1

    p = gmpy2.gcd(c1 - 1, n)
    q = n // p

    return p, q


def factor_dp(n, dp, e):
    """
    从n和dp恢复RSA质因数p和q
    
    参数:
        n: RSA模数
        dp: d mod (p-1)
        e: 公钥指数
    
    返回:
        (p, q): RSA质因数对
    
    异常:
        ValueError: 当恢复失败时抛出
    """
    # algorithm from https://eprint.iacr.org/2020/1506.pdf page 9
    print(f"🔧 开始从n,dp恢复质因数...")
    print(f"   输入参数: n={n}, dp={dp}, e={e}")
    
    p = 1
    v = 2
    max_attempts = 100
    
    for attempt in range(max_attempts):
        if p == 1:
            a = gmpy2.mpz(v) if hasattr(gmpy2, 'mpz') else v
            
            # 计算 a^(e*dp-1) mod n
            exponent = e * dp - 1
            t = gmpy2.powmod(a, exponent, n) - 1 if hasattr(gmpy2, 'powmod') else pow(a, exponent, n) - 1
            
            # 计算gcd
            p = gmpy2.gcd(t, n) if hasattr(gmpy2, 'gcd') else math.gcd(t, n)
            
            if p > 1 and p < n:
                # 找到了有效的因数
                q = n // p
                if p * q == n:
                    print(f"✅ 成功恢复质因数: p={p}, q={q}")
                    return p, q
                else:
                    # 继续尝试
                    p = 1
            
            v += 1
        else:
            break
    
    # 如果所有尝试都失败了
    error_msg = f"Factorization/dp: no success after {max_attempts} tries"
    print(f"❌ {error_msg}")
    raise ValueError(error_msg)


class RSA:
    def __init__(self, p=None, q=None, n=None, d=None, dp=None, e=DEFAULT_EXP):
        """
        Initialize RSA instance using primes (p, q)
        or modulus and private exponent (n, d)
        """

        self.e = e

        if p and q:
            assert gmpy2.is_prime(p), 'p is not prime'
            assert gmpy2.is_prime(q), 'q is not prime'

            self.p = p
            self.q = q
        elif n and d:
            self.p, self.q = factor_modulus(n, d, e)
        elif n and dp:
            self.p, self.q = factor_dp(n, dp, e)
        else:
            raise ValueError('Either (p, q) or (n, d) must be provided')

        self._calc_values()

    def _calc_values(self):
        self.n = self.p * self.q

        if self.p != self.q:
            phi = (self.p - 1) * (self.q - 1)
        else:
            phi = (self.p ** 2) - self.p

        self.d = gmpy2.invert(self.e, phi)

        # CRT-RSA precomputation
        self.dP = self.d % (self.p - 1)
        self.dQ = self.d % (self.q - 1)
        self.qInv = gmpy2.invert(self.q, self.p)

    def to_pem(self):
        """
        Return OpenSSL-compatible PEM encoded key
        """
        b64 = base64.b64encode(self.to_der()).decode()
        b64w = "\n".join(textwrap.wrap(b64, 64))
        return (PEM_TEMPLATE % b64w).encode()

    def to_der(self):
        """
        Return parameters as OpenSSL compatible DER encoded key
        """
        seq = Sequence()

        for idx, x in enumerate(
            [0, self.n, self.e, self.d, self.p, self.q, self.dP, self.dQ, self.qInv]
        ):
            seq.setComponentByPosition(idx, Integer(x))

        return encoder.encode(seq)

    def dump(self, verbose):
        vars = ['n', 'e', 'd', 'p', 'q']

        if verbose:
            vars += ['dP', 'dQ', 'qInv']

        for v in vars:
            self._dumpvar(v)

    def _dumpvar(self, var):
        val = getattr(self, var)

        def parts(s, n):
            return '\n'.join([s[i:i + n] for i in range(0, len(s), n)])

        if len(str(val)) <= 40:
            print('%s = %d (%#x)\n' % (var, val, val))
        else:
            print('%s =' % var)
            print(parts('%x' % val, 80) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()

    parser.add_argument('-n', type=lambda x: int(x, 0),
                        help='modulus. format : int or 0xhex')
    parser.add_argument('-p', type=lambda x: int(x, 0),
                        help='first prime number. format : int or 0xhex')
    parser.add_argument('-q', type=lambda x: int(x, 0),
                        help='second prime number. format : int or 0xhex')
    parser.add_argument('-d', type=lambda x: int(x, 0),
                        help='private exponent. format : int or 0xhex')
    parser.add_argument('-e', type=lambda x: int(x, 0),
                        help='public exponent (default: %d). format : int or 0xhex' %
                        DEFAULT_EXP, default=DEFAULT_EXP)
    parser.add_argument('--dp', type=lambda x: int(x, 0),
                        help='d (mod p-1) or d (mod q-1) : int or 0xhex')
    parser.add_argument('-o', '--output', help='output filename')
    parser.add_argument('-f', '--format', choices=['DER', 'PEM'], default='PEM',
                        help='output format (DER, PEM) (default: PEM)')
    parser.add_argument('-v', '--verbose', action='store_true', default=False,
                        help='also display CRT-RSA representation')

    args = parser.parse_args()

    if args.p and args.q:
        print('Using (p, q) to calculate RSA paramaters\n')
        rsa = RSA(p=args.p, q=args.q, e=args.e)
    elif args.n and args.d:
        print('Using (n, d) to calculate RSA parameters\n')
        rsa = RSA(n=args.n, d=args.d, e=args.e)
    elif args.n and args.dp:
        print('Using (n, dp) to calculate RSA parameters\n')
        rsa = RSA(n=args.n, dp=args.dp, e=args.e)
    else:
        parser.print_help()
        parser.error('Either (p, q), (n, d) or (n, dp) needs to be specified')

    if args.format == 'DER' and not args.output:
        parser.error('Output filename (-o) required for DER output')

    rsa.dump(args.verbose)

    if args.format == 'PEM':
        data = rsa.to_pem()
    elif args.format == 'DER':
        data = rsa.to_der()

    if args.output:
        print('Saving %s as %s' % (args.format, args.output))

        fp = open(args.output, 'wb')
        fp.write(data)
        fp.close()
    else:
        sys.stdout.buffer.write(data)
