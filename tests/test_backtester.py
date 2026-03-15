"""
백테스팅 엔진(engine/backtester.py) 단위 테스트.
외부 데이터 없이 고정 DataFrame으로 수익률, 수수료, 거래 내역을 검증한다.
"""
import pytest
import pandas as pd
from engine.backtester import Backtester, BacktestResult


def always_buy_strategy(df: pd.DataFrame) -> pd.Series:
    """첫 날 매수 신호, 마지막에서 두 번째 날 매도 신호 발생 → 마지막 날 체결."""
    signals = pd.Series(0, index=df.index)
    signals.iloc[0] = 1    # 첫 날 매수 신호 → 두 번째 날 체결
    signals.iloc[-2] = -1  # 마지막에서 두 번째 날 매도 신호 → 마지막 날 체결
    return signals


def never_trade_strategy(df: pd.DataFrame) -> pd.Series:
    """거래하지 않는 전략 (시그널 없음)."""
    return pd.Series(0, index=df.index)


class TestBacktesterBasic:
    """백테스터 기본 동작 테스트."""

    def test_결과_타입은_BacktestResult(self, sample_price_df):
        """run() 실행 결과가 BacktestResult 인스턴스여야 한다."""
        bt = Backtester(initial_capital=1_000_000)
        result = bt.run(sample_price_df, always_buy_strategy)
        assert isinstance(result, BacktestResult)

    def test_거래_없을_때_수익률은_0(self, flat_price_df):
        """거래가 없으면 수익률은 0이어야 한다."""
        bt = Backtester(initial_capital=1_000_000)
        result = bt.run(flat_price_df, never_trade_strategy)
        assert result.total_return == pytest.approx(0.0, abs=1e-6)

    def test_단조상승_매수보유_양수수익률(self, sample_price_df):
        """단조 상승 구간 매수 보유 전략은 양수 수익률을 가져야 한다."""
        bt = Backtester(initial_capital=1_000_000)
        result = bt.run(sample_price_df, always_buy_strategy)
        # 수수료/세금 반영 후에도 양수 기대 (19% 상승)
        assert result.total_return > 0

    def test_초기자본_설정(self, sample_price_df):
        """초기 자본이 결과에 반영되어야 한다."""
        bt = Backtester(initial_capital=5_000_000)
        result = bt.run(sample_price_df, always_buy_strategy)
        # 초기 자본이 다르면 최종 자본도 1,000,000과 달라야 함
        assert result.final_capital != 1_000_000


class TestBacktesterFees:
    """수수료 및 세금 반영 테스트 (한국 주식 기준)."""

    def test_수수료_반영_수익률_감소(self, sample_price_df):
        """수수료 없을 때보다 수수료 있을 때 수익률이 낮아야 한다."""
        bt_no_fee = Backtester(initial_capital=1_000_000, commission=0.0, tax=0.0)
        bt_with_fee = Backtester(initial_capital=1_000_000, commission=0.00015, tax=0.002)

        result_no_fee = bt_no_fee.run(sample_price_df, always_buy_strategy)
        result_with_fee = bt_with_fee.run(sample_price_df, always_buy_strategy)

        assert result_with_fee.total_return < result_no_fee.total_return

    def test_거래_횟수_카운트(self, sample_price_df):
        """always_buy_strategy는 최소 1회 이상 거래해야 한다."""
        bt = Backtester(initial_capital=1_000_000)
        result = bt.run(sample_price_df, always_buy_strategy)
        assert result.trade_count >= 1


class TestBacktestResult:
    """BacktestResult 필드 존재 및 타입 테스트."""

    def test_필수_필드_존재(self, sample_price_df):
        """BacktestResult에 필수 필드가 모두 존재해야 한다."""
        bt = Backtester(initial_capital=1_000_000)
        result = bt.run(sample_price_df, always_buy_strategy)

        assert hasattr(result, "total_return")
        assert hasattr(result, "max_drawdown")
        assert hasattr(result, "trade_count")
        assert hasattr(result, "win_rate")
        assert hasattr(result, "final_capital")

    def test_sprint5_신규_필드_존재(self, sample_price_df):
        """Sprint 5에서 추가된 신규 지표 필드가 존재해야 한다."""
        bt = Backtester(initial_capital=1_000_000)
        result = bt.run(sample_price_df, always_buy_strategy)

        assert hasattr(result, "sharpe_ratio")
        assert hasattr(result, "calmar_ratio")
        assert hasattr(result, "annualized_return")

    def test_sharpe_ratio_타입은_float(self, sample_price_df):
        """sharpe_ratio는 float 타입이어야 한다."""
        bt = Backtester(initial_capital=1_000_000)
        result = bt.run(sample_price_df, always_buy_strategy)
        assert isinstance(result.sharpe_ratio, float)

    def test_max_drawdown_음수_또는_0(self, sample_price_df):
        """최대 낙폭은 0 이하(0 포함)여야 한다."""
        bt = Backtester(initial_capital=1_000_000)
        result = bt.run(sample_price_df, always_buy_strategy)
        assert result.max_drawdown <= 0

    def test_win_rate_0_to_100_범위(self, sample_price_df):
        """승률은 0 이상 100 이하여야 한다."""
        bt = Backtester(initial_capital=1_000_000)
        result = bt.run(sample_price_df, always_buy_strategy)
        assert 0.0 <= result.win_rate <= 100.0
