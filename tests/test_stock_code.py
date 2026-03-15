"""
종목 코드 검증 모듈(utils/stock_code.py) 단위 테스트.
외부 API 호출 없이 순수 로직만 검증한다.
"""
import pytest
from utils.stock_code import parse_stock_codes, validate_stock_code


class TestValidateStockCode:
    """단일 종목 코드 검증 테스트."""

    def test_유효한_6자리_숫자_코드(self):
        """6자리 숫자 코드는 유효하다."""
        assert validate_stock_code("005930") is True

    def test_5자리_코드는_무효(self):
        """5자리 코드는 ValueError를 발생시켜야 한다."""
        with pytest.raises(ValueError, match="6자리"):
            validate_stock_code("05930")

    def test_7자리_코드는_무효(self):
        """7자리 코드는 ValueError를 발생시켜야 한다."""
        with pytest.raises(ValueError, match="6자리"):
            validate_stock_code("0059300")

    def test_영문자_포함_코드는_무효(self):
        """영문자 포함 코드는 ValueError를 발생시켜야 한다."""
        with pytest.raises(ValueError):
            validate_stock_code("ABC123")

    def test_빈_문자열은_무효(self):
        """빈 문자열은 ValueError를 발생시켜야 한다."""
        with pytest.raises(ValueError):
            validate_stock_code("")

    def test_공백만_있는_코드는_무효(self):
        """공백만 있는 문자열은 ValueError를 발생시켜야 한다."""
        with pytest.raises(ValueError):
            validate_stock_code("      ")

    def test_특수문자_포함_코드는_무효(self):
        """특수문자 포함 코드는 ValueError를 발생시켜야 한다."""
        with pytest.raises(ValueError):
            validate_stock_code("0059!0")


class TestParseStockCodes:
    """콤마 구분 종목 코드 파싱 테스트."""

    def test_단일_코드_파싱(self):
        """단일 코드를 리스트로 반환한다."""
        result = parse_stock_codes("005930")
        assert result == ["005930"]

    def test_콤마_구분_복수_코드_파싱(self):
        """콤마로 구분된 복수 코드를 리스트로 반환한다."""
        result = parse_stock_codes("005930,000660,035420")
        assert result == ["005930", "000660", "035420"]

    def test_공백_포함_콤마_구분_파싱(self):
        """콤마와 공백이 혼합된 입력을 정상 파싱한다."""
        result = parse_stock_codes("005930, 000660, 035420")
        assert result == ["005930", "000660", "035420"]

    def test_중복_코드_제거(self):
        """중복 코드는 하나만 남긴다 (순서 유지)."""
        result = parse_stock_codes("005930,005930,000660")
        assert result == ["005930", "000660"]

    def test_유효하지_않은_코드_포함_시_예외(self):
        """유효하지 않은 코드가 하나라도 포함되면 ValueError를 발생시킨다."""
        with pytest.raises(ValueError):
            parse_stock_codes("005930,INVALID")

    def test_빈_입력_예외(self):
        """빈 문자열 입력 시 ValueError를 발생시킨다."""
        with pytest.raises(ValueError):
            parse_stock_codes("")
