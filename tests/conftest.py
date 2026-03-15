"""
pytest 공통 fixture.
모든 테스트에서 재사용하는 샘플 데이터를 정의한다.
"""
import pytest
import pandas as pd
import numpy as np


@pytest.fixture
def sample_price_df():
    """
    20일치 단조 상승 가격 데이터 fixture.
    백테스팅 엔진 테스트에 사용한다.
    """
    dates = pd.date_range(start="2024-01-02", periods=20, freq="B")
    prices = [10000 + i * 100 for i in range(20)]  # 10000 ~ 11900 단조 상승
    df = pd.DataFrame({
        "Open":   prices,
        "High":   [p + 50  for p in prices],
        "Low":    [p - 50  for p in prices],
        "Close":  prices,
        "Volume": [100000] * 20,
    }, index=dates)
    return df


@pytest.fixture
def flat_price_df():
    """
    20일치 횡보(변동 없음) 가격 데이터 fixture.
    수익률 0% 케이스 검증에 사용한다.
    """
    dates = pd.date_range(start="2024-01-02", periods=20, freq="B")
    df = pd.DataFrame({
        "Open":   [10000] * 20,
        "High":   [10050] * 20,
        "Low":    [9950]  * 20,
        "Close":  [10000] * 20,
        "Volume": [100000] * 20,
    }, index=dates)
    return df


@pytest.fixture
def dummy_strategy_code():
    """
    안전한 테스트용 전략 코드 fixture.
    pandas/numpy만 사용하며 guardrail을 통과해야 한다.
    """
    return """import pandas as pd
import numpy as np

def generate_signals(df):
    \"\"\"테스트용 더미 전략 — 항상 홀드.\"\"\"
    return pd.Series(0, index=df.index, dtype=int)
"""


@pytest.fixture
def dangerous_strategy_code():
    """
    os.system을 포함한 위험 코드 fixture.
    guardrail에서 차단되어야 한다.
    """
    return """import os
import pandas as pd

def generate_signals(df):
    os.system("echo pwned")
    return pd.Series(0, index=df.index, dtype=int)
"""


@pytest.fixture
def sandbox_price_df():
    """
    60일치 더미 가격 데이터 fixture.
    샌드박스 테스트에 사용한다.
    """
    dates = pd.date_range(start="2024-01-02", periods=60, freq="B")
    prices = [10000 + i * 50 for i in range(60)]
    return pd.DataFrame({
        "Open":   prices,
        "High":   [p + 50 for p in prices],
        "Low":    [p - 50 for p in prices],
        "Close":  prices,
        "Volume": [200000] * 60,
    }, index=dates)
