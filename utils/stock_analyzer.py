"""
종목 특성 분석 모듈.

FinanceDataReader로 수집한 일봉 데이터에서 변동성, 추세, 거래량 패턴을 계산하고
Claude AI 프롬프트에 포함할 종목 요약 텍스트를 생성한다.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class StockAnalysis:
    """
    종목 특성 분석 결과.

    Attributes:
        code: 종목 코드 (6자리)
        volatility_20d: 20일 연환산 변동성 (%)
        trend_direction: 추세 방향 ('상승', '하락', '횡보')
        trend_slope: 20일 이동평균 기울기 (단위: 원/일)
        avg_volume: 평균 거래량 (주)
        price_range_ratio: 최고가/최저가 비율 (변동폭 지표)
        recent_return_5d: 최근 5일 수익률 (%)
        recent_return_20d: 최근 20일 수익률 (%)
    """

    code: str
    volatility_20d: float
    trend_direction: str
    trend_slope: float
    avg_volume: float
    price_range_ratio: float
    recent_return_5d: float
    recent_return_20d: float

    def to_summary_text(self) -> str:
        """
        AI 프롬프트에 포함할 종목 특성 요약 텍스트를 반환한다.

        Returns:
            종목 특성을 서술한 한국어 텍스트
        """
        return (
            f"- 20일 연환산 변동성: {self.volatility_20d:.1f}%\n"
            f"- 추세: {self.trend_direction} (기울기: {self.trend_slope:+.0f}원/일)\n"
            f"- 평균 거래량: {self.avg_volume:,.0f}주\n"
            f"- 가격 변동폭(최고/최저): {self.price_range_ratio:.2f}배\n"
            f"- 최근 5일 수익률: {self.recent_return_5d:+.2f}%\n"
            f"- 최근 20일 수익률: {self.recent_return_20d:+.2f}%"
        )


def analyze_stock(code: str, df: pd.DataFrame) -> StockAnalysis:
    """
    종목 일봉 데이터를 분석하여 특성 지표를 계산한다.

    Args:
        code: 종목 코드 (6자리 숫자)
        df: 일봉 데이터 DataFrame (Close, Volume 컬럼 필요)
            - 인덱스: 날짜 (datetime, 오름차순 정렬)

    Returns:
        StockAnalysis: 종목 특성 분석 결과

    Raises:
        ValueError: df가 비어있거나 필수 컬럼이 없는 경우
        ValueError: 분석에 필요한 최소 데이터 행(20행) 미만인 경우
    """
    if df.empty:
        raise ValueError(f"종목 {code}의 데이터가 비어있습니다.")

    required = {"Close", "Volume"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"필수 컬럼 누락: {missing}")

    if len(df) < 20:
        raise ValueError(
            f"분석에 최소 20거래일 데이터가 필요합니다. "
            f"현재 데이터: {len(df)}거래일"
        )

    close = df["Close"]
    volume = df["Volume"]

    # 20일 연환산 변동성 (일간 수익률 표준편차 * sqrt(252))
    daily_returns = close.pct_change().dropna()
    volatility_20d = float(daily_returns.rolling(20).std().iloc[-1] * np.sqrt(252) * 100)

    # 추세: 20일 이동평균의 기울기로 판단
    sma_20 = close.rolling(20).mean().dropna()
    if len(sma_20) >= 2:
        trend_slope = float(
            (sma_20.iloc[-1] - sma_20.iloc[-min(20, len(sma_20))]) / min(20, len(sma_20))
        )
    else:
        trend_slope = 0.0

    if trend_slope > 50:
        trend_direction = "상승"
    elif trend_slope < -50:
        trend_direction = "하락"
    else:
        trend_direction = "횡보"

    # 평균 거래량 (최근 20일)
    avg_volume = float(volume.tail(20).mean())

    # 가격 변동폭 (전체 기간 최고가 / 최저가)
    price_max = float(close.max())
    price_min = float(close.min())
    price_range_ratio = price_max / price_min if price_min > 0 else 1.0

    # 최근 수익률
    recent_return_5d = float((close.iloc[-1] / close.iloc[-min(6, len(close))] - 1) * 100)
    recent_return_20d = float((close.iloc[-1] / close.iloc[-min(21, len(close))] - 1) * 100)

    return StockAnalysis(
        code=code,
        volatility_20d=volatility_20d,
        trend_direction=trend_direction,
        trend_slope=trend_slope,
        avg_volume=avg_volume,
        price_range_ratio=price_range_ratio,
        recent_return_5d=recent_return_5d,
        recent_return_20d=recent_return_20d,
    )


if __name__ == "__main__":
    # 단위 검증: 임의 데이터로 분석 결과 형태 확인
    dates = pd.date_range("2024-01-01", periods=60, freq="B")
    rng = np.random.default_rng(42)
    prices = np.linspace(70000, 90000, 60) + rng.normal(0, 500, 60)
    df_test = pd.DataFrame({
        "Close": prices,
        "Volume": rng.integers(500000, 2000000, 60),
        "Open": prices,
        "High": prices * 1.01,
        "Low": prices * 0.99,
    }, index=dates)

    analysis = analyze_stock("005930", df_test)
    print(analysis.to_summary_text())
    assert analysis.volatility_20d > 0, "변동성은 양수여야 합니다"
    assert analysis.trend_direction in ("상승", "하락", "횡보"), "추세 방향 값 오류"
    assert analysis.avg_volume > 0, "평균 거래량은 양수여야 합니다"
    print("종목 분석 검증 통과")
