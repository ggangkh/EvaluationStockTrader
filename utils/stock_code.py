"""
한국 주식 종목 코드 검증 및 파싱 유틸리티.

KRX 종목 코드는 반드시 6자리 숫자여야 합니다.
"""
import re
from typing import List


def validate_stock_code(code: str) -> bool:
    """
    단일 종목 코드가 유효한지 검증한다.

    Args:
        code: 검증할 종목 코드 문자열

    Returns:
        True이면 유효한 6자리 숫자 코드

    Raises:
        ValueError: 6자리 숫자가 아닌 경우
    """
    stripped = code.strip() if code else ""
    if not stripped or not re.fullmatch(r"\d{6}", stripped):
        raise ValueError(
            f"종목 코드는 6자리 숫자여야 합니다: '{code}' (입력값 오류)"
        )
    return True


def parse_stock_codes(codes_str: str) -> List[str]:
    """
    콤마 구분 종목 코드 문자열을 파싱하여 검증된 리스트를 반환한다.

    Args:
        codes_str: 콤마로 구분된 종목 코드 문자열 (예: "005930, 000660, 035420")

    Returns:
        검증된 6자리 종목 코드 리스트 (중복 제거, 순서 유지)

    Raises:
        ValueError: 종목 코드가 6자리 숫자가 아닌 경우
        ValueError: 유효한 종목 코드가 하나도 없는 경우
    """
    if not codes_str or not codes_str.strip():
        raise ValueError("종목 코드를 입력해주세요.")

    raw_codes = [c.strip() for c in codes_str.split(",")]
    seen = set()
    result = []

    for code in raw_codes:
        if not code:
            continue
        if not re.fullmatch(r"\d{6}", code):
            raise ValueError(
                f"종목 코드는 6자리 숫자여야 합니다: '{code}' (입력값 오류)"
            )
        if code not in seen:
            seen.add(code)
            result.append(code)

    if not result:
        raise ValueError("유효한 종목 코드가 없습니다.")

    return result


if __name__ == "__main__":
    # 검증 테스트
    assert parse_stock_codes("005930") == ["005930"]
    assert parse_stock_codes("005930, 000660") == ["005930", "000660"]
    assert parse_stock_codes("005930,005930") == ["005930"]  # 중복 제거

    try:
        parse_stock_codes("ABC")
        assert False, "예외가 발생해야 합니다"
    except ValueError as e:
        assert "6자리 숫자" in str(e)

    try:
        parse_stock_codes("12345")  # 5자리
        assert False, "예외가 발생해야 합니다"
    except ValueError as e:
        assert "6자리 숫자" in str(e)

    print("모든 검증 통과")
