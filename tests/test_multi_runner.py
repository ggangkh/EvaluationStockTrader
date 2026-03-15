"""
멀티 러너(engine/multi_runner.py) 단위 테스트.
진화 루프(evolution.py)와 데이터 수집을 Mock으로 대체하여 네트워크/API 호출 없이 검증한다.
"""
import pytest
import pandas as pd
from unittest.mock import patch, MagicMock
from engine.multi_runner import MultiRunner


def _make_mock_result(code: str, total_return: float = 0.05):
    """테스트용 Mock 결과 생성 헬퍼."""
    mock = MagicMock()
    mock.total_return = total_return
    mock.max_drawdown = -0.1
    mock.trade_count = 10
    mock.win_rate = 60.0
    mock.sharpe_ratio = 1.2
    mock.annualized_return = 0.08
    return mock


def _make_mock_df():
    """테스트용 Mock DataFrame 생성 헬퍼."""
    dates = pd.date_range(start="2024-01-02", periods=10, freq="B")
    return pd.DataFrame({
        "Open": [10000] * 10,
        "High": [10100] * 10,
        "Low":  [9900]  * 10,
        "Close": [10050] * 10,
        "Volume": [100000] * 10,
    }, index=dates)


class TestMultiRunner:
    """MultiRunner 기본 동작 테스트."""

    @patch("engine.multi_runner.fetch_stock_data")
    @patch("engine.multi_runner.run_evolution")
    def test_단일_종목_실행(self, mock_evolve, mock_fetch):
        """단일 종목을 실행하면 해당 종목 결과가 반환되어야 한다."""
        mock_fetch.return_value = _make_mock_df()
        mock_evolve.return_value = _make_mock_result("005930")

        runner = MultiRunner()
        results = runner.run(codes=["005930"], generations=1)

        assert "005930" in results
        mock_evolve.assert_called_once()

    @patch("engine.multi_runner.fetch_stock_data")
    @patch("engine.multi_runner.run_evolution")
    def test_복수_종목_모두_반환(self, mock_evolve, mock_fetch):
        """복수 종목 실행 시 모든 종목의 결과가 딕셔너리에 포함되어야 한다."""
        mock_fetch.return_value = _make_mock_df()
        mock_evolve.side_effect = [
            _make_mock_result("005930"),
            _make_mock_result("000660"),
        ]

        runner = MultiRunner()
        results = runner.run(codes=["005930", "000660"], generations=1)

        assert "005930" in results
        assert "000660" in results
        assert len(results) == 2

    @patch("engine.multi_runner.fetch_stock_data")
    @patch("engine.multi_runner.run_evolution")
    def test_한_종목_실패_시_나머지_정상(self, mock_evolve, mock_fetch):
        """한 종목이 예외를 발생시켜도 나머지 종목은 결과를 반환해야 한다."""
        mock_fetch.return_value = _make_mock_df()
        mock_evolve.side_effect = [
            Exception("AI API 오류"),
            _make_mock_result("000660"),
        ]

        runner = MultiRunner()
        results = runner.run(codes=["005930", "000660"], generations=1)

        # 성공 종목은 정상 결과, 실패 종목은 None
        assert "000660" in results
        assert results["000660"] is not None

    def test_종목_수_상한_초과_예외(self):
        """최대 종목 수(10개) 초과 시 ValueError를 발생시켜야 한다."""
        codes = [f"00{str(i).zfill(4)}" for i in range(11)]  # 11개

        runner = MultiRunner(max_codes=10)
        with pytest.raises(ValueError, match="최대"):
            runner.run(codes=codes, generations=1)
