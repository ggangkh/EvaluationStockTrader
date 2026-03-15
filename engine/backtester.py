"""
한국 주식 백테스팅 엔진.

KRX 규정을 반영한 수수료/세금/상하한가 처리를 포함한다.

수수료율: 0.015% (매수 + 매도)
세금: 0.20% (매도 시만 부과)
상하한가: 전일 종가 대비 ±30%
"""
from dataclasses import dataclass, field
from typing import Callable, List, Optional

import pandas as pd


# 한국 주식 거래 비용 상수
COMMISSION_RATE = 0.00015   # 수수료 0.015%
TAX_RATE = 0.002            # 세금 0.20% (매도 시)
PRICE_LIMIT_RATIO = 0.30    # 상하한가 ±30%


@dataclass
class Trade:
    """개별 거래 기록."""
    date: pd.Timestamp
    action: str            # "BUY" 또는 "SELL"
    price: float           # 체결 가격 (수수료/세금 제외)
    shares: int            # 거래 수량
    cost: float            # 실제 비용 (수수료/세금 포함)


@dataclass
class BacktestResult:
    """백테스팅 결과."""
    total_return: float           # 총 수익률 (%)
    max_drawdown: float           # 최대 낙폭 (%)
    trade_count: int              # 총 거래 횟수
    win_rate: float               # 승률 (%)
    final_capital: float          # 최종 자본 (원)
    trades: List[Trade] = field(default_factory=list)
    # Sprint 5 추가 지표
    sharpe_ratio: float = 0.0       # 샤프 지수 (연환산, 무위험 수익률 0% 가정)
    calmar_ratio: float = 0.0       # 칼마 지수 = 연환산 수익률 / |최대 낙폭|
    annualized_return: float = 0.0  # 연환산 수익률 (CAGR)

    def __str__(self) -> str:
        return (
            f"총 수익률: {self.total_return:.2f}%\n"
            f"연환산 수익률: {self.annualized_return:.4f}\n"
            f"최대 낙폭: {self.max_drawdown:.2f}%\n"
            f"Sharpe Ratio: {self.sharpe_ratio:.4f}\n"
            f"Calmar Ratio: {self.calmar_ratio:.4f}\n"
            f"거래 횟수: {self.trade_count}회\n"
            f"승률: {self.win_rate:.1f}%\n"
            f"최종 자산: {self.final_capital:,.0f}원"
        )


def _is_within_price_limit(price: float, prev_close: float) -> bool:
    """
    상하한가 범위 내 가격인지 검증한다.

    Args:
        price: 체결 예정 가격
        prev_close: 전일 종가

    Returns:
        True이면 정상 범위, False이면 상하한가 초과
    """
    if prev_close <= 0:
        return True  # 기준가 없으면 제한 없음
    upper_limit = prev_close * (1 + PRICE_LIMIT_RATIO)
    lower_limit = prev_close * (1 - PRICE_LIMIT_RATIO)
    return lower_limit <= price <= upper_limit


TRADING_DAYS = 252  # 연간 거래일 수 (한국 주식시장 기준)


def run_backtest(
    df: pd.DataFrame,
    strategy_fn: Callable[[pd.DataFrame], pd.Series],
    initial_capital: float = 10_000_000,
    commission: float = COMMISSION_RATE,
    tax: float = TAX_RATE,
) -> BacktestResult:
    """
    전략 함수를 사용하여 백테스팅을 실행한다.

    매수 시점: 시그널 발생 다음날 시가에 전체 자본으로 매수 (1주 단위)
    매도 시점: 매도 시그널 발생 다음날 시가에 전량 매도

    Args:
        df: 일봉 데이터 DataFrame (Open, High, Low, Close, Volume 컬럼 필요)
        strategy_fn: 시그널 생성 함수 (generate_signals 인터페이스 준수)
        initial_capital: 초기 투자 자본 (기본값: 1,000만원)
        commission: 매수/매도 수수료율 (기본값: 0.015%)
        tax: 매도 세금율 (기본값: 0.20%)

    Returns:
        BacktestResult: 수익률, 최대낙폭, 거래 횟수, 승률, Sharpe/Calmar/연환산 수익률 포함

    Raises:
        ValueError: df가 비어있거나 필수 컬럼이 없는 경우
    """
    required_columns = {"Open", "High", "Low", "Close"}
    if df.empty:
        raise ValueError("가격 데이터가 비어있습니다.")
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"필수 컬럼 누락: {missing}")

    signals = strategy_fn(df)

    cash = float(initial_capital)
    shares_held = 0
    trades: List[Trade] = []
    portfolio_values: List[float] = []

    # 시그널은 당일 계산, 실제 체결은 다음날 시가
    for i in range(len(df)):
        date = df.index[i]
        open_price = df["Open"].iloc[i]
        close_price = df["Close"].iloc[i]
        prev_close = df["Close"].iloc[i - 1] if i > 0 else open_price

        # 상하한가 체크
        if not _is_within_price_limit(open_price, prev_close):
            portfolio_values.append(cash + shares_held * open_price)
            continue

        # 전일 시그널로 오늘 체결
        if i > 0:
            prev_signal = signals.iloc[i - 1]

            if prev_signal == 1 and shares_held == 0:
                # 매수: 전체 자본으로 최대 수량 매수
                cost_per_share = open_price * (1 + commission)
                if cost_per_share > 0:
                    shares_to_buy = int(cash / cost_per_share)
                    if shares_to_buy > 0:
                        total_cost = shares_to_buy * cost_per_share
                        cash -= total_cost
                        shares_held = shares_to_buy
                        trades.append(Trade(
                            date=date,
                            action="BUY",
                            price=open_price,
                            shares=shares_to_buy,
                            cost=total_cost,
                        ))

            elif prev_signal == -1 and shares_held > 0:
                # 매도: 전량 매도 (수수료 + 세금)
                sell_deduction = open_price * (commission + tax)
                proceeds_per_share = open_price - sell_deduction
                proceeds = shares_held * proceeds_per_share

                cash += proceeds
                trades.append(Trade(
                    date=date,
                    action="SELL",
                    price=open_price,
                    shares=shares_held,
                    cost=proceeds,
                ))
                shares_held = 0

        portfolio_values.append(cash + shares_held * close_price)

    # 마지막 날 보유 중이면 종가로 청산 (수수료/세금 적용)
    if shares_held > 0:
        last_close = df["Close"].iloc[-1]
        proceeds = shares_held * last_close * (1 - commission - tax)
        cash += proceeds
        shares_held = 0

    final_value = cash

    # 총 수익률 계산
    total_return = (final_value / initial_capital - 1) * 100

    # 최대 낙폭 계산
    values_series = pd.Series(portfolio_values)
    peak = values_series.cummax()
    drawdown = (values_series - peak) / peak * 100
    max_drawdown = float(drawdown.min())

    # 승률 계산 (완결된 매수→매도 라운드트립 기준)
    buy_trades = [t for t in trades if t.action == "BUY"]
    sell_trades = [t for t in trades if t.action == "SELL"]
    trade_count = len(sell_trades)

    win_count = 0
    round_trips = min(len(buy_trades), len(sell_trades))
    if round_trips > 0:
        for bp, sp in zip(buy_trades, sell_trades):
            net_buy = bp.price * (1 + commission)
            net_sell = sp.price * (1 - commission - tax)
            if net_sell > net_buy:
                win_count += 1
        win_rate = win_count / round_trips * 100
    else:
        win_rate = 0.0

    # Sharpe Ratio, Calmar Ratio, 연환산 수익률 계산 (Sprint 5)
    daily_returns = values_series.pct_change().dropna()

    if len(daily_returns) > 0 and daily_returns.std() > 0:
        sharpe = float((daily_returns.mean() / daily_returns.std()) * (TRADING_DAYS ** 0.5))
    else:
        sharpe = 0.0

    n_days = len(values_series)
    if n_days > 1 and values_series.iloc[0] > 0:
        annualized = float(
            (values_series.iloc[-1] / values_series.iloc[0]) ** (TRADING_DAYS / n_days) - 1
        )
    else:
        annualized = 0.0

    if max_drawdown < 0:
        calmar = float(annualized / abs(max_drawdown / 100))
    else:
        calmar = 0.0

    return BacktestResult(
        total_return=total_return,
        max_drawdown=max_drawdown,
        trade_count=trade_count,
        win_rate=win_rate,
        final_capital=final_value,
        trades=trades,
        sharpe_ratio=round(sharpe, 4),
        calmar_ratio=round(calmar, 4),
        annualized_return=round(annualized, 4),
    )


class Backtester:
    """
    백테스팅 엔진 클래스.

    run_backtest 함수의 객체지향 래퍼.
    """

    def __init__(
        self,
        initial_capital: float = 10_000_000,
        commission: float = COMMISSION_RATE,
        tax: float = TAX_RATE,
    ):
        """
        Args:
            initial_capital: 초기 투자 자본 (원)
            commission: 수수료율 (기본값: 0.015%)
            tax: 매도 세금율 (기본값: 0.20%)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.tax = tax

    def run(
        self,
        df: pd.DataFrame,
        strategy_fn: Callable[[pd.DataFrame], pd.Series],
    ) -> BacktestResult:
        """
        전략 함수를 실행하여 백테스팅 결과를 반환한다.

        Args:
            df: 일봉 데이터 DataFrame
            strategy_fn: 시그널 생성 함수

        Returns:
            BacktestResult 인스턴스
        """
        return run_backtest(df, strategy_fn, self.initial_capital, self.commission, self.tax)


if __name__ == "__main__":
    import numpy as np
    from strategies.strategy_default import generate_signals

    dates = pd.date_range("2024-01-02", periods=100, freq="B")
    prices = np.linspace(70000, 90000, 100)  # 단순 상승 추세
    df_test = pd.DataFrame({
        "Open": prices,
        "High": prices * 1.01,
        "Low": prices * 0.99,
        "Close": prices,
        "Volume": [1_000_000] * 100,
    }, index=dates)

    result = run_backtest(df_test, generate_signals)
    print(result)
    assert result.total_return is not None
    assert result.max_drawdown <= 0
    print("백테스터 검증 통과")
