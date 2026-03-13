"""
FinanceDataReader를 사용한 한국 주식 일봉 데이터 수집 모듈.

네트워크 오류 시 최대 3회 재시도하며, 데이터가 없는 종목은 예외를 발생시킨다.
"""
import time
from typing import Optional

import FinanceDataReader as fdr
import pandas as pd


def fetch_stock_data(
    code: str,
    start: str,
    end: str,
    max_retries: int = 3,
    retry_delay: float = 2.0,
) -> pd.DataFrame:
    """
    FinanceDataReader로 종목의 일봉 데이터를 수집한다.

    Args:
        code: 종목 코드 (6자리 숫자, 예: "005930")
        start: 시작일 (YYYY-MM-DD 형식, 예: "2024-01-01")
        end: 종료일 (YYYY-MM-DD 형식, 예: "2024-12-31")
        max_retries: 네트워크 오류 시 최대 재시도 횟수 (기본값: 3)
        retry_delay: 재시도 간격 초 (기본값: 2.0)

    Returns:
        pandas DataFrame: 컬럼 [Date(인덱스), Open, High, Low, Close, Volume]
        - 날짜 오름차순 정렬
        - 결측값(NaN) 행 제거

    Raises:
        ValueError: 수집된 데이터가 없는 경우 (존재하지 않는 종목 코드 등)
        ConnectionError: max_retries 초과 후에도 데이터를 가져오지 못한 경우
    """
    last_error: Optional[Exception] = None

    for attempt in range(1, max_retries + 1):
        try:
            df = fdr.DataReader(code, start, end)

            if df is None or df.empty:
                raise ValueError(
                    f"종목 코드 {code}에 대한 데이터가 없습니다. "
                    f"기간: {start} ~ {end}. 종목 코드를 확인해주세요."
                )

            # 필수 컬럼 존재 확인
            required_columns = {"Open", "High", "Low", "Close", "Volume"}
            missing = required_columns - set(df.columns)
            if missing:
                raise ValueError(f"수집 데이터에 필수 컬럼이 없습니다: {missing}")

            # 결측값 제거 및 날짜 오름차순 정렬
            df = df.dropna(subset=list(required_columns))
            df = df.sort_index()

            return df[["Open", "High", "Low", "Close", "Volume"]]

        except ValueError:
            raise  # 데이터 없음 오류는 재시도 불필요
        except Exception as e:
            last_error = e
            if attempt < max_retries:
                print(
                    f"  [재시도 {attempt}/{max_retries}] {code} 데이터 수집 중 오류: {e}"
                )
                time.sleep(retry_delay)

    raise ConnectionError(
        f"종목 코드 {code} 데이터 수집 실패 ({max_retries}회 재시도 초과): {last_error}"
    )


if __name__ == "__main__":
    # 실제 API 호출 검증 (네트워크 필요)
    print("삼성전자(005930) 2024년 데이터 수집 중...")
    df = fetch_stock_data("005930", "2024-01-01", "2024-12-31")
    print(f"수집 완료: {len(df)}행, 컬럼: {list(df.columns)}")
    print(df.head())

    # 존재하지 않는 종목 검증
    try:
        fetch_stock_data("999999", "2024-01-01", "2024-12-31")
    except ValueError as e:
        print(f"예상된 예외 발생: {e}")
