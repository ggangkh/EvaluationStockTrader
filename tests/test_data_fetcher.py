"""
데이터 수집 모듈(utils/data_fetcher.py) 단위 테스트.
FinanceDataReader를 Mock으로 대체하여 네트워크 호출 없이 검증한다.
"""
import pytest
import pandas as pd
from unittest.mock import patch
from utils.data_fetcher import fetch_stock_data


def _make_sample_df(periods: int = 20) -> pd.DataFrame:
    """테스트용 샘플 DataFrame 생성 헬퍼."""
    dates = pd.date_range(start="2024-01-02", periods=periods, freq="B")
    return pd.DataFrame({
        "Open":   [10000] * periods,
        "High":   [10100] * periods,
        "Low":    [9900]  * periods,
        "Close":  [10050] * periods,
        "Volume": [500000] * periods,
    }, index=dates)


class TestFetchStockData:
    """fetch_stock_data 함수 동작 테스트."""

    @patch("utils.data_fetcher.fdr.DataReader")
    def test_정상_데이터_반환(self, mock_reader):
        """정상 응답 시 DataFrame을 반환해야 한다."""
        mock_reader.return_value = _make_sample_df(20)

        df = fetch_stock_data("005930", "2024-01-01", "2024-01-31")

        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        mock_reader.assert_called_once()

    @patch("utils.data_fetcher.fdr.DataReader")
    def test_필수_컬럼_존재(self, mock_reader):
        """반환 DataFrame에 필수 컬럼이 있어야 한다."""
        mock_reader.return_value = _make_sample_df(20)

        df = fetch_stock_data("005930", "2024-01-01", "2024-01-31")

        for col in ["Open", "High", "Low", "Close", "Volume"]:
            assert col in df.columns, f"컬럼 '{col}' 누락"

    @patch("utils.data_fetcher.fdr.DataReader")
    def test_빈_DataFrame_반환_시_예외(self, mock_reader):
        """빈 DataFrame 반환 시 ValueError를 발생시켜야 한다."""
        mock_reader.return_value = pd.DataFrame()

        with pytest.raises((ValueError, Exception)):
            fetch_stock_data("999999", "2024-01-01", "2024-01-31")

    @patch("utils.data_fetcher.fdr.DataReader")
    def test_네트워크_오류_시_재시도(self, mock_reader):
        """네트워크 오류 발생 시 재시도 로직이 동작해야 한다."""
        # 첫 2회 실패, 3회째 성공
        mock_reader.side_effect = [
            Exception("네트워크 오류"),
            Exception("타임아웃"),
            _make_sample_df(20),
        ]

        df = fetch_stock_data("005930", "2024-01-01", "2024-01-31", retry_delay=0.0)
        assert isinstance(df, pd.DataFrame)
        assert mock_reader.call_count == 3

    @patch("utils.data_fetcher.fdr.DataReader")
    def test_최대_재시도_초과_시_예외(self, mock_reader):
        """최대 재시도 횟수(3회) 초과 시 예외를 발생시켜야 한다."""
        mock_reader.side_effect = Exception("지속적 네트워크 오류")

        with pytest.raises(Exception):
            fetch_stock_data("005930", "2024-01-01", "2024-01-31", retry_delay=0.0)

        assert mock_reader.call_count == 3
