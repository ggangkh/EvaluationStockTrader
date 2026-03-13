"""
매매 전략 인터페이스 정의.

모든 전략 파일(strategy_{code}.py 포함)은 반드시 이 인터페이스를 준수해야 한다.
"""
import pandas as pd


def generate_signals(df: pd.DataFrame) -> pd.Series:
    """
    가격 데이터를 받아 매매 시그널 시리즈를 반환한다.

    이 함수는 전략 인터페이스로, 실제 구현은 각 strategy_*.py 파일에서 오버라이드한다.

    Args:
        df: 일봉 데이터 DataFrame
            - 인덱스: 날짜 (datetime)
            - 컬럼: Open, High, Low, Close, Volume

    Returns:
        pd.Series: 시그널 시리즈 (인덱스: 날짜)
            - 1: 매수
            - -1: 매도
            - 0: 홀드 (아무 행동 없음)

    Note:
        - 시그널 값은 반드시 {-1, 0, 1} 중 하나여야 한다.
        - 인덱스는 입력 df의 인덱스와 동일해야 한다.
    """
    raise NotImplementedError("generate_signals()를 구현해야 합니다.")
