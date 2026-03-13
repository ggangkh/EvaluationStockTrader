"""
기본 이동평균 교차 전략.

단기 이동평균(5일)이 장기 이동평균(20일)을 상향 돌파하면 매수,
하향 돌파하면 매도 시그널을 생성한다.
"""
import pandas as pd


def generate_signals(df: pd.DataFrame) -> pd.Series:
    """
    단순 이동평균(SMA) 교차 전략으로 매매 시그널을 생성한다.

    Args:
        df: 일봉 데이터 DataFrame (Open, High, Low, Close, Volume 컬럼 필요)

    Returns:
        pd.Series: 매매 시그널 (1: 매수, -1: 매도, 0: 홀드)

    Note:
        - 단기 SMA: 5일, 장기 SMA: 20일
        - 초기 20일간은 이동평균 계산 불가로 시그널 0 처리
        - 황금 교차(단기 > 장기, 전일 단기 <= 장기): 매수(1)
        - 죽음 교차(단기 < 장기, 전일 단기 >= 장기): 매도(-1)
    """
    short_window = 5
    long_window = 20

    close = df["Close"]
    sma_short = close.rolling(window=short_window, min_periods=short_window).mean()
    sma_long = close.rolling(window=long_window, min_periods=long_window).mean()

    signals = pd.Series(0, index=df.index, dtype=int)

    # 황금 교차: 매수
    golden_cross = (sma_short > sma_long) & (sma_short.shift(1) <= sma_long.shift(1))
    # 죽음 교차: 매도
    death_cross = (sma_short < sma_long) & (sma_short.shift(1) >= sma_long.shift(1))

    signals[golden_cross] = 1
    signals[death_cross] = -1

    return signals


if __name__ == "__main__":
    import numpy as np

    dates = pd.date_range("2024-01-01", periods=60)
    # 상승 후 하락 패턴
    prices = np.concatenate([
        np.linspace(10000, 12000, 30),
        np.linspace(12000, 9000, 30),
    ])
    df_test = pd.DataFrame({"Close": prices}, index=dates)
    df_test["Open"] = df_test["Close"]
    df_test["High"] = df_test["Close"] * 1.01
    df_test["Low"] = df_test["Close"] * 0.99
    df_test["Volume"] = 1000000

    signals = generate_signals(df_test)
    assert set(signals.unique()).issubset({-1, 0, 1}), "시그널 값은 -1, 0, 1이어야 합니다"
    assert len(signals) == len(df_test), "시그널 길이가 입력 데이터와 달라야 합니다"
    buy_count = (signals == 1).sum()
    sell_count = (signals == -1).sum()
    print(f"매수 시그널: {buy_count}회, 매도 시그널: {sell_count}회")
    print("전략 검증 통과")
