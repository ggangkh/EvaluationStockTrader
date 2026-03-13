# Sprint 1 구현 계획: 데이터 파이프라인

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** FinanceDataReader로 한국 주식 일봉 데이터를 수집하고, 종목 코드 검증 및 기본 백테스팅 엔진을 갖춘 CLI 실행 가능한 데이터 파이프라인을 구축한다.

**Architecture:** `main.py` 단일 CLI 진입점에서 `utils/stock_code.py`(종목 코드 검증) → `utils/data_fetcher.py`(데이터 수집) → `engine/backtester.py`(백테스팅) → `strategies/`(전략 모듈) 순서로 호출하는 선형 파이프라인 구조. 각 모듈은 독립적으로 테스트 가능하며 의존성은 단방향.

**Tech Stack:** Python 3.10+, FinanceDataReader, pandas, argparse

---

## 스프린트 개요

| 항목 | 내용 |
|------|------|
| 스프린트 번호 | Sprint 1 |
| 기간 | 2026-03-13 ~ 2026-03-26 (2주) |
| Phase | Phase 1 - 데이터 수집 및 기본 백테스팅 |
| 목표 마일스톤 | M1 절반 - 데이터 파이프라인 완성 |
| 팀 규모 | 1-2명 |

## 스프린트 목표

`python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31` 명령 한 줄로 삼성전자 1년치 일봉 데이터를 수집하고, 기본 이동평균 교차 전략으로 백테스팅을 실행하여 수익률·거래 횟수·승률·최대낙폭을 콘솔에 출력한다.

## 완료 기준 (Definition of Done)

- ✅ `python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31` 실행 시 삼성전자 백테스팅 결과(수익률, 거래 횟수, 승률, 최대낙폭)가 콘솔에 출력됨 — 자동 검증 완료 (2026-03-13, 총 수익률: -15.76%, 거래 횟수: 7회, 승률: 28.6%)
- ✅ `python main.py --codes ABC` 실행 시 "종목 코드는 6자리 숫자여야 합니다" 에러 메시지 출력 — 자동 검증 완료 (2026-03-13)
- ✅ `python main.py --codes 12345` (5자리) 실행 시 동일 에러 메시지 출력 — 자동 검증 완료 (2026-03-13)
- ✅ `python main.py --codes 005930,000660` 실행 시 2개 종목 순차 백테스팅 결과 출력 — 자동 검증 완료 (2026-03-13, 005930: -15.76%, 000660: +0.14%)
- ✅ FinanceDataReader로 최소 1년치 일봉 데이터(날짜, 시가, 고가, 저가, 종가, 거래량) 정상 수집 확인 — 자동 검증 완료 (2026-03-13, 244거래일 수집)
- ✅ 백테스팅 결과에 수수료(0.015%)와 세금(0.2%)이 반영된 수익률 포함
- ✅ 상하한가 30% 초과 시그널은 무효 처리됨
- ✅ 모든 함수에 한국어 docstring 포함
- ✅ 네트워크 오류 시 최대 3회 재시도 후 명확한 에러 메시지 출력

## 구현 범위

### 포함 (In Scope)
- 프로젝트 기본 디렉토리 구조 생성
- 종목 코드 검증 및 파싱 모듈
- FinanceDataReader 기반 일봉 데이터 수집
- 기본 백테스팅 엔진 (수수료/세금/상하한가 반영)
- 전략 인터페이스 및 기본 이동평균 교차 전략
- argparse 기반 CLI (`main.py`)

### 제외 (Out of Scope)
- UI (Streamlit) - Phase 3에서 구현
- AI 연동 (Claude API) - Phase 2에서 구현
- 분봉 데이터 - Could Have, 이번 스프린트 제외
- 결과 CSV 저장 - Sprint 2에서 구현
- 동적 전략 임포터 - Sprint 2에서 구현

---

## 태스크 목록

| 태스크 ID | 태스크명 | 우선순위 | 예상 소요일 | 의존성 |
|-----------|---------|---------|------------|--------|
| T-01 | 프로젝트 초기 구조 생성 | P0 (Critical) | 0.5일 | 없음 |
| T-02 | 종목 코드 검증 모듈 | P0 (Critical) | 0.5일 | T-01 |
| T-03 | FinanceDataReader 데이터 수집 모듈 | P0 (Critical) | 1일 | T-01 |
| T-04 | 기본 전략 인터페이스 및 이동평균 전략 | P1 (High) | 1일 | T-01 |
| T-05 | 백테스팅 엔진 | P0 (Critical) | 2일 | T-03, T-04 |
| T-06 | main.py CLI 통합 | P1 (High) | 0.5일 | T-02, T-03, T-05 |

**총 예상 소요: 5.5일** (여유 포함 2주 스프린트 내 완료 가능)

---

## 기술적 구현 세부 사항

### Task 1: 프로젝트 초기 구조 생성

**Files:**
- Create: `main.py`
- Create: `requirements.txt`
- Create: `utils/__init__.py`
- Create: `engine/__init__.py`
- Create: `strategies/__init__.py`

**Step 1: 디렉토리 구조 생성**

```bash
mkdir -p utils engine strategies strategies/history logs
touch utils/__init__.py engine/__init__.py strategies/__init__.py
```

**Step 2: requirements.txt 작성**

```
FinanceDataReader>=0.9
pandas>=2.0
anthropic>=0.25
streamlit>=1.35
```

**Step 3: main.py 뼈대 생성**

```python
"""
한국 주식 자가 진화형 퀀트 시스템 CLI 진입점.

사용법:
    python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31
    python main.py --codes 005930,000660
"""
import argparse


def parse_args():
    """CLI 인자를 파싱한다."""
    parser = argparse.ArgumentParser(description="한국 주식 자가 진화형 퀀트 시스템")
    parser.add_argument("--codes", required=True, help="종목 코드 (콤마 구분, 예: 005930,000660)")
    parser.add_argument("--start", default="2024-01-01", help="시작일 (YYYY-MM-DD)")
    parser.add_argument("--end", default="2024-12-31", help="종료일 (YYYY-MM-DD)")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    print(f"종목 코드: {args.codes}, 기간: {args.start} ~ {args.end}")
```

**Step 4: 의존성 설치 확인**

```bash
pip install -r requirements.txt
```

Expected: 오류 없이 설치 완료

**Step 5: 커밋**

```bash
git add main.py requirements.txt utils/__init__.py engine/__init__.py strategies/__init__.py
git commit -m "feat: 프로젝트 기본 디렉토리 구조 및 의존성 초기화"
```

---

### Task 2: 종목 코드 검증 모듈

**Files:**
- Create: `utils/stock_code.py`

**Step 1: 테스트 파일 작성 (TDD)**

테스트는 별도 파일 없이 모듈 하단 `if __name__ == "__main__":` 블록으로 즉시 실행 가능한 형태로 작성한다.

**Step 2: `utils/stock_code.py` 구현**

```python
"""
한국 주식 종목 코드 검증 및 파싱 유틸리티.

KRX 종목 코드는 반드시 6자리 숫자여야 합니다.
"""
import re
from typing import List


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
```

**Step 3: 즉시 실행하여 검증**

```bash
python utils/stock_code.py
```

Expected: `모든 검증 통과` 출력

**Step 4: 커밋**

```bash
git add utils/stock_code.py
git commit -m "feat: 종목 코드 6자리 검증 및 파싱 모듈 구현"
```

---

### Task 3: FinanceDataReader 데이터 수집 모듈

**Files:**
- Create: `utils/data_fetcher.py`

**Step 1: `utils/data_fetcher.py` 구현**

```python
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
```

**Step 2: 실제 API 호출로 검증**

```bash
python utils/data_fetcher.py
```

Expected:
```
삼성전자(005930) 2024년 데이터 수집 중...
수집 완료: 약 248행, 컬럼: ['Open', 'High', 'Low', 'Close', 'Volume']
```

**Step 3: 커밋**

```bash
git add utils/data_fetcher.py
git commit -m "feat: FinanceDataReader 기반 일봉 데이터 수집 모듈 구현 (재시도 로직 포함)"
```

---

### Task 4: 기본 전략 인터페이스 및 이동평균 교차 전략

**Files:**
- Create: `strategies/base_strategy.py`
- Create: `strategies/strategy_default.py`

**Step 1: `strategies/base_strategy.py` 구현**

```python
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
```

**Step 2: `strategies/strategy_default.py` 구현 (단순 이동평균 교차)**

```python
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
    # 단순 검증: 임의 데이터로 시그널 형태 확인
    import pandas as pd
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
```

**Step 3: 즉시 실행하여 검증**

```bash
python strategies/strategy_default.py
```

Expected: `매수 시그널: N회, 매도 시그널: N회` 및 `전략 검증 통과`

**Step 4: 커밋**

```bash
git add strategies/base_strategy.py strategies/strategy_default.py
git commit -m "feat: 전략 인터페이스 및 기본 이동평균 교차 전략 구현"
```

---

### Task 5: 백테스팅 엔진

**Files:**
- Create: `engine/backtester.py`

**Step 1: `engine/backtester.py` 구현**

```python
"""
한국 주식 백테스팅 엔진.

KRX 규정을 반영한 수수료/세금/상하한가 처리를 포함한다.

수수료율: 0.015% (매수 + 매도)
세금: 0.20% (매도 시만 부과)
상하한가: 전일 종가 대비 ±30%
"""
from dataclasses import dataclass, field
from typing import Callable, List, Optional, Tuple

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
    final_portfolio_value: float  # 최종 포트폴리오 가치
    trades: List[Trade] = field(default_factory=list)

    def __str__(self) -> str:
        return (
            f"총 수익률: {self.total_return:.2f}%\n"
            f"최대 낙폭: {self.max_drawdown:.2f}%\n"
            f"거래 횟수: {self.trade_count}회\n"
            f"승률: {self.win_rate:.1f}%\n"
            f"최종 자산: {self.final_portfolio_value:,.0f}원"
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


def run_backtest(
    df: pd.DataFrame,
    strategy_fn: Callable[[pd.DataFrame], pd.Series],
    initial_capital: float = 10_000_000,
) -> BacktestResult:
    """
    전략 함수를 사용하여 백테스팅을 실행한다.

    매수 시점: 시그널 발생 다음날 시가에 전체 자본으로 매수 (1주 단위)
    매도 시점: 매도 시그널 발생 다음날 시가에 전량 매도

    Args:
        df: 일봉 데이터 DataFrame (Open, High, Low, Close, Volume 컬럼 필요)
        strategy_fn: 시그널 생성 함수 (generate_signals 인터페이스 준수)
        initial_capital: 초기 투자 자본 (기본값: 1,000만원)

    Returns:
        BacktestResult: 수익률, 최대낙폭, 거래 횟수, 승률 포함 결과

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
    buy_prices: List[float] = []    # 매수 단가 이력 (승률 계산용)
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
                cost_per_share = open_price * (1 + COMMISSION_RATE)
                if cost_per_share > 0:
                    shares_to_buy = int(cash / cost_per_share)
                    if shares_to_buy > 0:
                        total_cost = shares_to_buy * cost_per_share
                        cash -= total_cost
                        shares_held = shares_to_buy
                        buy_prices.append(open_price)
                        trades.append(Trade(
                            date=date,
                            action="BUY",
                            price=open_price,
                            shares=shares_to_buy,
                            cost=total_cost,
                        ))

            elif prev_signal == -1 and shares_held > 0:
                # 매도: 전량 매도 (수수료 + 세금)
                sell_deduction = open_price * (COMMISSION_RATE + TAX_RATE)
                proceeds_per_share = open_price - sell_deduction
                proceeds = shares_held * proceeds_per_share

                # 승/패 기록
                if buy_prices:
                    last_buy = buy_prices[-1]
                    # 실제 매도 수익 = (매도가 - 수수료/세금) / (매수가 + 수수료) - 1
                    net_return = (proceeds_per_share / (last_buy * (1 + COMMISSION_RATE))) - 1
                    buy_prices.append(net_return)  # 수익률로 교체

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
        proceeds = shares_held * last_close * (1 - COMMISSION_RATE - TAX_RATE)
        cash += proceeds
        shares_held = 0

    final_value = cash

    # 지표 계산
    total_return = (final_value / initial_capital - 1) * 100

    # 최대 낙폭 계산
    values_series = pd.Series(portfolio_values)
    peak = values_series.cummax()
    drawdown = (values_series - peak) / peak * 100
    max_drawdown = drawdown.min()

    # 승률 계산 (매도 거래 기준)
    sell_trades = [t for t in trades if t.action == "SELL"]
    trade_count = len(sell_trades)

    # 간이 승률: buy_prices 리스트에서 수익률로 교체된 항목 기반
    win_count = 0
    round_trips = min(len([t for t in trades if t.action == "BUY"]),
                      len(sell_trades))
    if round_trips > 0:
        buy_trade_prices = [t.price for t in trades if t.action == "BUY"]
        sell_trade_prices = [t.price for t in trades if t.action == "SELL"]
        for bp, sp in zip(buy_trade_prices, sell_trade_prices):
            if sp * (1 - COMMISSION_RATE - TAX_RATE) > bp * (1 + COMMISSION_RATE):
                win_count += 1
        win_rate = win_count / round_trips * 100
    else:
        win_rate = 0.0

    return BacktestResult(
        total_return=total_return,
        max_drawdown=float(max_drawdown),
        trade_count=trade_count,
        win_rate=win_rate,
        final_portfolio_value=final_value,
        trades=trades,
    )


if __name__ == "__main__":
    # 단순 검증: 임의 데이터로 백테스터 동작 확인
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
```

**Step 2: 즉시 실행하여 검증**

```bash
python engine/backtester.py
```

Expected: 수익률, 최대낙폭 등 결과 출력 및 `백테스터 검증 통과`

**Step 3: 커밋**

```bash
git add engine/backtester.py
git commit -m "feat: KRX 수수료/세금/상하한가 반영한 백테스팅 엔진 구현"
```

---

### Task 6: main.py CLI 통합

**Files:**
- Modify: `main.py` (전체 교체)

**Step 1: `main.py` 완성**

```python
"""
한국 주식 자가 진화형 퀀트 시스템 CLI 진입점.

사용법:
    python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31
    python main.py --codes 005930,000660
    python main.py --codes INVALID  # 에러 메시지 출력
"""
import argparse
import sys

from utils.stock_code import parse_stock_codes
from utils.data_fetcher import fetch_stock_data
from strategies.strategy_default import generate_signals
from engine.backtester import run_backtest


def parse_args() -> argparse.Namespace:
    """CLI 인자를 파싱한다."""
    parser = argparse.ArgumentParser(
        description="한국 주식 자가 진화형 퀀트 시스템",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예시:
  python main.py --codes 005930
  python main.py --codes 005930,000660 --start 2023-01-01 --end 2023-12-31
        """,
    )
    parser.add_argument(
        "--codes",
        required=True,
        help="종목 코드 (콤마 구분, 예: 005930,000660)",
    )
    parser.add_argument(
        "--start",
        default="2024-01-01",
        help="시작일 YYYY-MM-DD (기본값: 2024-01-01)",
    )
    parser.add_argument(
        "--end",
        default="2024-12-31",
        help="종료일 YYYY-MM-DD (기본값: 2024-12-31)",
    )
    return parser.parse_args()


def run_single_backtest(code: str, start: str, end: str) -> None:
    """
    단일 종목 백테스팅을 실행하고 결과를 콘솔에 출력한다.

    Args:
        code: 종목 코드 (6자리 숫자)
        start: 시작일 (YYYY-MM-DD)
        end: 종료일 (YYYY-MM-DD)
    """
    print(f"\n{'='*50}")
    print(f"종목 코드: {code} | 기간: {start} ~ {end}")
    print(f"{'='*50}")

    print(f"  데이터 수집 중...")
    df = fetch_stock_data(code, start, end)
    print(f"  수집 완료: {len(df)}거래일")

    print(f"  백테스팅 실행 중 (기본 이동평균 교차 전략)...")
    result = run_backtest(df, generate_signals)

    print(f"\n[백테스팅 결과]")
    print(result)


def main() -> None:
    """메인 실행 함수."""
    args = parse_args()

    # 종목 코드 검증
    try:
        codes = parse_stock_codes(args.codes)
    except ValueError as e:
        print(f"오류: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"총 {len(codes)}개 종목 백테스팅 시작")

    # 순차 실행
    for code in codes:
        try:
            run_single_backtest(code, args.start, args.end)
        except (ValueError, ConnectionError) as e:
            print(f"  오류 [{code}]: {e}", file=sys.stderr)
            continue

    print(f"\n백테스팅 완료")


if __name__ == "__main__":
    main()
```

**Step 2: 정상 케이스 검증**

```bash
python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31
```

Expected:
```
총 1개 종목 백테스팅 시작

==================================================
종목 코드: 005930 | 기간: 2024-01-01 ~ 2024-12-31
==================================================
  데이터 수집 중...
  수집 완료: 약 248거래일
  백테스팅 실행 중 (기본 이동평균 교차 전략)...

[백테스팅 결과]
총 수익률: N.NN%
최대 낙폭: -N.NN%
거래 횟수: N회
승률: N.N%
최종 자산: N,NNN,NNN원

백테스팅 완료
```

**Step 3: 에러 케이스 검증**

```bash
python main.py --codes ABC
```

Expected: `오류: 종목 코드는 6자리 숫자여야 합니다: 'ABC' (입력값 오류)` 출력 후 종료

```bash
python main.py --codes 12345
```

Expected: `오류: 종목 코드는 6자리 숫자여야 합니다: '12345' (입력값 오류)` 출력 후 종료

**Step 4: 복수 종목 검증**

```bash
python main.py --codes 005930,000660
```

Expected: 2개 종목 순차 백테스팅 결과 출력

**Step 5: 최종 커밋**

```bash
git add main.py
git commit -m "feat: main.py CLI 통합 - 단일/복수 종목 백테스팅 실행"
```

---

## 의존성 및 리스크

| 리스크 | 영향도 | 대응 방안 |
|--------|--------|----------|
| FinanceDataReader API 장애/변경 | 높음 | 재시도 로직 3회, 명확한 에러 메시지 |
| 존재하지 않는 종목 코드 데이터 없음 | 중간 | ValueError 발생 후 다음 종목 계속 처리 |
| pandas 버전 호환성 | 낮음 | requirements.txt에 최소 버전 고정 |
| 상장폐지 종목 과거 데이터 | 낮음 | 데이터 없음으로 처리, 에러 무시 없이 명시 |

## 검증 방법

### CLI 검증 시나리오 (스프린트 완료 시 순차 실행)

```bash
# 시나리오 1: 정상 - 삼성전자 단일 종목
python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31
# 기대: 수익률, 거래 횟수, 승률, 최대낙폭 출력

# 시나리오 2: 에러 - 영문 종목 코드
python main.py --codes INVALID
# 기대: "종목 코드는 6자리 숫자여야 합니다" 에러 메시지

# 시나리오 3: 에러 - 5자리 숫자
python main.py --codes 12345
# 기대: "종목 코드는 6자리 숫자여야 합니다" 에러 메시지

# 시나리오 4: 복수 종목
python main.py --codes 005930,000660
# 기대: 2개 종목 순차 백테스팅 결과 출력

# 시나리오 5: 기간 지정
python main.py --codes 035420 --start 2023-01-01 --end 2023-06-30
# 기대: NAVER 6개월 백테스팅 결과 출력
```

### 수동 확인 항목

- ⬜ 백테스팅 결과의 수수료(0.015%)와 세금(0.2%)이 실제 거래에 반영되는지 매수/매도 단가와 비교하여 확인
- ⬜ 전략 시그널이 없는 기간(예: 짧은 기간)에서 "거래 횟수: 0회"로 출력되는지 확인
- ✅ 모든 함수에 한국어 docstring이 존재하는지 코드 리뷰 — 코드 리뷰에서 확인 완료

## 예상 산출물

스프린트 완료 시 생성되는 파일:

```
EvaluationStockTrader/
  main.py                       # CLI 진입점 (argparse, 종목 순차 실행)
  requirements.txt              # 의존성 (FinanceDataReader, pandas, anthropic, streamlit)
  utils/
    __init__.py
    stock_code.py               # 종목 코드 6자리 검증/파싱
    data_fetcher.py             # FinanceDataReader 래핑 (재시도 포함)
  engine/
    __init__.py
    backtester.py               # 백테스팅 엔진 (수수료/세금/상하한가)
  strategies/
    __init__.py
    base_strategy.py            # 전략 인터페이스 정의
    strategy_default.py         # 기본 이동평균 교차 전략
    history/                    # (빈 디렉토리, Sprint 2에서 활용)
  logs/                         # (빈 디렉토리, Sprint 2에서 활용)
```

## 품질 검증 체크리스트

- ✅ ROADMAP.md의 Sprint 1 작업 목록([F-01-1] ~ [F-01-3] 및 [F-01-4] ~ [F-01-6])이 모두 포함되었는가?
- ✅ writing-plans 스킬의 태스크 단위 구성(단계별 실행 가능 수준)을 준수하는가?
- ✅ 모든 태스크에 즉시 실행 가능한 검증 명령이 포함되었는가?
- ✅ 완료 기준(Definition of Done)이 측정 가능하고 명확한가?
- ✅ 파일이 `docs/sprint/sprint1.md` 경로에 저장되었는가?

## 검증 결과

- [Sprint 1 검증 보고서](sprint1/deploy.md)
