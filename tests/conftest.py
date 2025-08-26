# -*- coding: utf-8 -*-
"""
pytest配置文件
"""

import pytest
import sys
from pathlib import Path

# 添加src目录到Python路径
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

@pytest.fixture
def sample_rsa_keys():
    """提供测试用的RSA密钥样本"""
    return {
        'small': {
            'p': 61, 'q': 53, 'n': 3233, 'e': 17,
            'd': 413, 'phi': 3120
        },
        'medium': {
            'p': 1009, 'q': 1013, 'n': 1022117, 'e': 65537,
            'd': 983, 'phi': 1020096
        }
    }

@pytest.fixture  
def factor_test_cases():
    """提供因数分解测试用例"""
    return [
        {'n': 15, 'expected': [3, 5]},
        {'n': 77, 'expected': [7, 11]},
        {'n': 3233, 'expected': [53, 61]},
        {'n': 1022117, 'expected': [1009, 1013]}
    ]
