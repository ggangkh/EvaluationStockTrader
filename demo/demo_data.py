"""
데모 모드용 샘플 데이터 생성기.

실제 FinanceDataReader 호출 없이 미리 정의된 샘플 종목 데이터와
AI 진화 결과를 반환한다.

ANTHROPIC_API_KEY 없이 대시보드를 체험할 수 있도록
미리 정의된 진화 결과와 전략 코드 샘플을 반환한다.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.evolution import GenerationResult


# 데모 종목 목록
DEMO_CODES = ["005930", "000660", "035420"]


def make_demo_df(code: str, n_days: int = 250) -> pd.DataFrame:
    """
    가상의 일봉 데이터 DataFrame을 생성한다.

    Args:
        code: 종목 코드 (시드값으로 사용)
        n_days: 거래일 수

    Returns:
        Open, High, Low, Close, Volume 컬럼 포함 DataFrame
    """
    rng = np.random.default_rng(seed=int(code))
    dates = pd.bdate_range("2024-01-02", periods=n_days)
    # 무작위 워크로 가격 시뮬레이션
    returns = rng.normal(0.0005, 0.015, n_days)
    base_price = {"005930": 70000, "000660": 130000, "035420": 180000}.get(code, 50000)
    close = base_price * np.cumprod(1 + returns)
    df = pd.DataFrame(
        {
            "Open": close * (1 + rng.uniform(-0.005, 0.005, n_days)),
            "High": close * (1 + rng.uniform(0.005, 0.015, n_days)),
            "Low": close * (1 - rng.uniform(0.005, 0.015, n_days)),
            "Close": close,
            "Volume": rng.integers(500_000, 5_000_000, n_days),
        },
        index=dates,
    )
    return df


def make_demo_history(code: str, generations: int = 3) -> list[GenerationResult]:
    """
    데모용 진화 이력을 생성한다.

    Args:
        code: 종목 코드 (시드값으로 사용)
        generations: 세대 수

    Returns:
        GenerationResult 리스트
    """
    rng = np.random.default_rng(seed=int(code) + 1)
    history = []
    prev_return = rng.uniform(-5.0, 5.0)

    for gen in range(1, generations + 1):
        new_return = prev_return + rng.uniform(-3.0, 5.0)
        adopted = new_return > prev_return
        history.append(
            GenerationResult(
                generation=gen,
                total_return=round(float(new_return), 2),
                max_drawdown=round(float(rng.uniform(-15.0, -3.0)), 2),
                trade_count=int(rng.integers(5, 30)),
                win_rate=round(float(rng.uniform(40.0, 70.0)), 1),
                adopted=adopted,
            )
        )
        if adopted:
            prev_return = new_return

    return history


def make_demo_strategy_versions(code: str, n_versions: int = 3) -> list[str]:
    """
    데모용 전략 코드 버전 목록을 반환한다.

    Args:
        code: 종목 코드
        n_versions: 버전 수 (기본 + n_versions 세대)

    Returns:
        전략 코드 문자열 리스트
    """
    base_code = f'''"""
{code} 종목 기본 이동평균 교차 전략 (데모).
"""
import pandas as pd

def generate_signals(df: pd.DataFrame) -> pd.Series:
    """단기(5일) vs 장기(20일) 이동평균 교차 전략."""
    short_ma = df["Close"].rolling(5).mean()
    long_ma = df["Close"].rolling(20).mean()
    signals = pd.Series(0, index=df.index)
    signals[short_ma > long_ma] = 1
    signals[short_ma <= long_ma] = -1
    return signals
'''
    evolved_template = '''"""
{code} 종목 AI 진화 전략 v{gen} (데모).
"""
import pandas as pd

def generate_signals(df: pd.DataFrame) -> pd.Series:
    """RSI + 볼린저 밴드 복합 전략 (세대 {gen})."""
    close = df["Close"]
    # RSI 계산
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / (loss + 1e-9)
    rsi = 100 - (100 / (1 + rs))
    # 볼린저 밴드
    ma20 = close.rolling(20).mean()
    std20 = close.rolling(20).std()
    upper = ma20 + 2 * std20
    lower = ma20 - 2 * std20
    signals = pd.Series(0, index=df.index)
    signals[(rsi < 30) & (close < lower)] = 1   # 과매도 + 하단 돌파 -> 매수
    signals[(rsi > 70) & (close > upper)] = -1  # 과매수 + 상단 돌파 -> 매도
    return signals
'''
    versions = [base_code]
    for gen in range(1, n_versions + 1):
        versions.append(evolved_template.format(code=code, gen=gen))
    return versions


def get_demo_logs(code: str, generations: int = 3) -> list[str]:
    """
    데모용 AI 로그 라인을 반환한다.

    Args:
        code: 종목 코드
        generations: 세대 수

    Returns:
        로그 문자열 리스트
    """
    logs = [
        f"[데모] {code} 종목 AI 전략 진화 시뮬레이션 (실제 API 미사용)",
        f"[데모] 기간: 2024-01-01 ~ 2024-12-31, 초기 자본: 10,000,000원",
        f"[데모] [기준] 현재 전략 백테스팅 중...",
        f"[데모] 기준 수익률: -15.76%",
    ]
    for gen in range(1, generations + 1):
        logs.extend([
            f"[데모] [세대 {gen}/{generations}] 진화 중...",
            f"[데모] 변동성: 28.3%, 추세: 횡보",
            f"[데모] Claude AI에 전략 생성 요청 중...",
            f"[데모] {gen}세대: RSI + 볼린저 밴드 복합 전략",
            f"[데모] {gen}세대 완료",
        ])
    return logs
