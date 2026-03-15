# Sprint 5 구현 계획

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 통합 테스트 스위트 구축, 백테스팅 결과 CSV 저장, 추가 성과 지표(Sharpe/Calmar/연환산 수익률), 자동 스케줄링 배치 스크립트를 구현하여 기술 부채를 해소하고 시스템 신뢰성을 높인다.

**Architecture:** `tests/` 디렉토리에 pytest 기반 단위 테스트를 모듈별로 분리 작성하고, `engine/result_exporter.py`로 CSV 저장 기능을 추가한다. `engine/backtester.py`의 `BacktestResult`에 Sharpe Ratio, Calmar Ratio, 연환산 수익률을 계산하여 포함하며, `scripts/daily_evolve.py`로 cron 실행용 배치 스크립트를 제공한다. 모든 테스트는 외부 API 호출 없이 고정 데이터(fixture)만 사용한다.

**Tech Stack:** Python 3.11+, pytest, unittest.mock, pandas, numpy, pathlib, csv, logging

---

## 스프린트 개요

| 항목 | 내용 |
|------|------|
| 스프린트 번호 | Sprint 5 (Backlog 기술 부채 해소) |
| 기간 | 2026-03-13 ~ 2026-03-27 (2주) |
| Phase | Post-MVP Backlog |
| 목표 마일스톤 | 테스트 커버리지 확보, 백테스팅 고도화, 자동 스케줄링 |
| 팀 규모 | 1-2명 소규모 팀 |
| 브랜치 | sprint5 |

## 스프린트 목표

`pytest tests/ -v` 한 줄로 전체 테스트가 외부 API 호출 없이 통과하고, `python main.py --codes 005930 --output results/` 실행 시 `results/` 디렉토리에 백테스팅 결과 CSV가 저장된다. `BacktestResult`에는 Sharpe Ratio, Calmar Ratio, 연환산 수익률이 포함되어 콘솔에 출력되며, `scripts/daily_evolve.py`를 cron 또는 직접 실행하면 환경변수에서 종목 코드를 읽어 자동 진화를 수행하고 결과를 로그 파일로 저장한다.

## 완료 기준 (Definition of Done)

- ⬜ `pytest tests/ -v` 실행 시 전체 테스트 통과 (외부 API 호출 없음)
- ⬜ `tests/test_stock_code.py` — 종목 코드 검증 테스트 (정상/예외 케이스)
- ⬜ `tests/test_backtester.py` — 백테스팅 엔진 테스트 (수익률 계산, 수수료 반영)
- ⬜ `tests/test_data_fetcher.py` — 데이터 수집 Mock 테스트 (네트워크 격리)
- ⬜ `tests/test_strategy_generator.py` — 전략 생성기 테스트 (코드 저장/로드/폴백)
- ⬜ `tests/test_multi_runner.py` — 멀티 러너 테스트 (단일/복수 종목, 오류 격리)
- ⬜ `python main.py --codes 005930 --output results/` 실행 시 `results/005930_backtest.csv` 파일 생성
- ⬜ `BacktestResult`에 `sharpe_ratio`, `calmar_ratio`, `annualized_return` 필드 포함
- ⬜ `scripts/daily_evolve.py` 실행 가능 (`EVOLVE_CODES` 환경변수 기반)
- ⬜ 모든 신규 코드에 한국어 docstring 포함

## 구현 범위

### 포함 항목
- **[기술부채-01]** `tests/` 디렉토리 + pytest 설정 (`pytest.ini`)
- **[기술부채-02]** `tests/test_stock_code.py` — 종목 코드 검증 단위 테스트
- **[기술부채-03]** `tests/test_backtester.py` — 백테스팅 엔진 단위 테스트
- **[기술부채-04]** `tests/test_data_fetcher.py` — 데이터 수집 Mock 테스트
- **[기술부채-05]** `tests/test_strategy_generator.py` — 전략 생성기 단위 테스트
- **[기술부채-06]** `tests/test_multi_runner.py` — 멀티 러너 단위 테스트
- **[백테스팅고도화-01]** `engine/result_exporter.py` — CSV 저장 모듈
- **[백테스팅고도화-02]** `main.py`에 `--output` 옵션 추가
- **[백테스팅고도화-03]** `engine/backtester.py`의 `BacktestResult` 확장 (Sharpe/Calmar/연환산)
- **[스케줄링-01]** `scripts/daily_evolve.py` — 배치 스크립트

### 제외 항목 (다음 스프린트 이후)
- 실시간 데이터 연동
- 포트폴리오 최적화
- 알림 시스템 (텔레그램/슬랙)
- 데이터베이스 도입

---

## 의존성 및 리스크

| 항목 | 내용 | 대응 방안 |
|------|------|-----------|
| BacktestResult 구조 변경 | 기존 코드(evolution.py, app.py)가 필드 참조 시 깨질 수 있음 | 신규 필드만 추가(하위 호환 유지), 기존 필드 변경 금지 |
| Sharpe Ratio 계산 | 일봉 기준 연환산 시 거래일 수(252) 가정 필요 | 거래일 수 상수로 명시(`TRADING_DAYS = 252`) |
| pytest + FinanceDataReader | 실제 API 호출 없이 테스트 필요 | `unittest.mock.patch`로 `FinanceDataReader.DataReader` 모킹 |
| `--output` 옵션 + 멀티 종목 | 여러 종목 결과를 별도 파일로 저장 | `{output_dir}/{code}_backtest.csv` 패턴 사용 |
| scripts/ 디렉토리 부재 | 신규 디렉토리 생성 필요 | `scripts/__init__.py` 없이 단독 스크립트로 제공 |

---

## Task 1: pytest 환경 구축 및 tests/test_stock_code.py

**목표:** pytest 실행 환경을 구성하고, 종목 코드 검증 모듈의 모든 동작을 단위 테스트로 문서화한다.

**파일:**
- 생성: `pytest.ini`
- 생성: `tests/__init__.py`
- 생성: `tests/test_stock_code.py`

### Step 1: `pytest.ini` 작성

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short
```

### Step 2: `tests/__init__.py` 생성 (빈 파일)

```python
```

### Step 3: `tests/test_stock_code.py` 작성

```python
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
```

### Step 4: 테스트 실행하여 실패 확인

```bash
pytest tests/test_stock_code.py -v
```

예상 결과: `utils/stock_code.py`의 `validate_stock_code`, `parse_stock_codes` 함수 존재 여부에 따라 PASSED 또는 ImportError

### Step 5: 테스트 통과 확인 후 커밋

```bash
git add pytest.ini tests/__init__.py tests/test_stock_code.py
git commit -m "테스트: 종목 코드 검증 단위 테스트 및 pytest 환경 구축"
```

---

## Task 2: tests/test_backtester.py

**목표:** 백테스팅 엔진의 핵심 로직(수익률 계산, 수수료/세금 반영, 거래 내역)을 고정 데이터로 검증한다.

**파일:**
- 생성: `tests/conftest.py` (공통 fixture)
- 생성: `tests/test_backtester.py`

### Step 1: `tests/conftest.py` 작성 (공통 fixture)

```python
"""
pytest 공통 fixture.
모든 테스트에서 재사용하는 샘플 데이터를 정의한다.
"""
import pytest
import pandas as pd
import numpy as np


@pytest.fixture
def sample_price_df():
    """
    20일치 단조 상승 가격 데이터 fixture.
    백테스팅 엔진 테스트에 사용한다.
    """
    dates = pd.date_range(start="2024-01-02", periods=20, freq="B")
    prices = [10000 + i * 100 for i in range(20)]  # 10000 ~ 11900 단조 상승
    df = pd.DataFrame({
        "Open":   prices,
        "High":   [p + 50  for p in prices],
        "Low":    [p - 50  for p in prices],
        "Close":  prices,
        "Volume": [100000] * 20,
    }, index=dates)
    return df


@pytest.fixture
def flat_price_df():
    """
    20일치 횡보(변동 없음) 가격 데이터 fixture.
    수익률 0% 케이스 검증에 사용한다.
    """
    dates = pd.date_range(start="2024-01-02", periods=20, freq="B")
    df = pd.DataFrame({
        "Open":   [10000] * 20,
        "High":   [10050] * 20,
        "Low":    [9950]  * 20,
        "Close":  [10000] * 20,
        "Volume": [100000] * 20,
    }, index=dates)
    return df
```

### Step 2: `tests/test_backtester.py` 작성

```python
"""
백테스팅 엔진(engine/backtester.py) 단위 테스트.
외부 데이터 없이 고정 DataFrame으로 수익률, 수수료, 거래 내역을 검증한다.
"""
import pytest
import pandas as pd
from engine.backtester import Backtester, BacktestResult


def always_buy_strategy(df: pd.DataFrame) -> pd.Series:
    """첫 날 매수 후 계속 보유하는 전략 (항상 BUY 시그널)."""
    signals = pd.Series(0, index=df.index)
    signals.iloc[0] = 1   # 첫 날 매수
    signals.iloc[-1] = -1  # 마지막 날 매도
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
        # 초기 자본이 다르면 최종 자본도 달라야 함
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
        """Sprint 5에서 추가되는 신규 지표 필드가 존재해야 한다."""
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

    def test_win_rate_0_to_1_범위(self, sample_price_df):
        """승률은 0 이상 1 이하여야 한다."""
        bt = Backtester(initial_capital=1_000_000)
        result = bt.run(sample_price_df, always_buy_strategy)
        assert 0.0 <= result.win_rate <= 1.0
```

### Step 3: 테스트 실행하여 실패 확인 (신규 필드 없으므로 FAIL 예상)

```bash
pytest tests/test_backtester.py -v
```

예상 결과: `test_sprint5_신규_필드_존재` 등에서 `AttributeError` 발생 (Task 4에서 수정 예정)

### Step 4: 통과 가능한 기존 테스트만 확인 후 커밋

```bash
git add tests/conftest.py tests/test_backtester.py
git commit -m "테스트: 백테스팅 엔진 단위 테스트 추가"
```

---

## Task 3: tests/test_data_fetcher.py

**목표:** FinanceDataReader API를 Mock으로 대체하여 네트워크 없이 데이터 수집 로직을 검증한다.

**파일:**
- 생성: `tests/test_data_fetcher.py`

### Step 1: `tests/test_data_fetcher.py` 작성

```python
"""
데이터 수집 모듈(utils/data_fetcher.py) 단위 테스트.
FinanceDataReader를 Mock으로 대체하여 네트워크 호출 없이 검증한다.
"""
import pytest
import pandas as pd
from unittest.mock import patch, MagicMock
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

        df = fetch_stock_data("005930", "2024-01-01", "2024-01-31")
        assert isinstance(df, pd.DataFrame)
        assert mock_reader.call_count == 3

    @patch("utils.data_fetcher.fdr.DataReader")
    def test_최대_재시도_초과_시_예외(self, mock_reader):
        """최대 재시도 횟수(3회) 초과 시 예외를 발생시켜야 한다."""
        mock_reader.side_effect = Exception("지속적 네트워크 오류")

        with pytest.raises(Exception):
            fetch_stock_data("005930", "2024-01-01", "2024-01-31")

        assert mock_reader.call_count == 3
```

### Step 2: 테스트 실행

```bash
pytest tests/test_data_fetcher.py -v
```

예상 결과: `fdr` import 경로가 `utils.data_fetcher.fdr`이 아닌 경우 조정 필요 (실제 파일 확인 후 `patch` 경로 수정)

### Step 3: 커밋

```bash
git add tests/test_data_fetcher.py
git commit -m "테스트: 데이터 수집 Mock 단위 테스트 추가"
```

---

## Task 4: engine/backtester.py — BacktestResult 확장 (Sharpe/Calmar/연환산)

**목표:** `BacktestResult`에 `sharpe_ratio`, `calmar_ratio`, `annualized_return` 세 필드를 추가하고, `Backtester.run()` 내부에서 자동 계산한다.

**파일:**
- 수정: `engine/backtester.py`

### Step 1: 현재 BacktestResult 구조 확인

```bash
grep -n "BacktestResult\|dataclass\|@dataclass\|total_return\|max_drawdown" engine/backtester.py | head -30
```

### Step 2: `engine/backtester.py` 수정 — 신규 필드 및 계산 로직 추가

`BacktestResult` 데이터클래스에 세 필드를 추가하고 `run()` 메서드 말미에 계산 로직을 삽입한다.

**추가할 필드 (BacktestResult 클래스 내부):**

```python
# Sprint 5 추가 지표
sharpe_ratio: float = 0.0       # 샤프 지수 (연환산, 무위험 수익률 0% 가정)
calmar_ratio: float = 0.0       # 칼마 지수 = 연환산 수익률 / |최대 낙폭|
annualized_return: float = 0.0  # 연환산 수익률 (CAGR)
```

**계산 로직 (run() 메서드 내부, return 직전에 삽입):**

```python
TRADING_DAYS = 252  # 연간 거래일 수 (한국 주식시장 기준)

# 일별 수익률 시리즈 계산
daily_returns = portfolio_values.pct_change().dropna()

# Sharpe Ratio (연환산, 무위험 수익률 0% 가정)
if daily_returns.std() > 0:
    sharpe = (daily_returns.mean() / daily_returns.std()) * (TRADING_DAYS ** 0.5)
else:
    sharpe = 0.0

# 연환산 수익률 (CAGR)
n_days = len(portfolio_values)
if n_days > 1 and portfolio_values.iloc[0] > 0:
    annualized = ((portfolio_values.iloc[-1] / portfolio_values.iloc[0])
                  ** (TRADING_DAYS / n_days)) - 1
else:
    annualized = 0.0

# Calmar Ratio = 연환산 수익률 / |최대 낙폭|
if result.max_drawdown < 0:
    calmar = annualized / abs(result.max_drawdown)
else:
    calmar = 0.0

result.sharpe_ratio = round(float(sharpe), 4)
result.calmar_ratio = round(float(calmar), 4)
result.annualized_return = round(float(annualized), 4)
```

> **주의:** `portfolio_values`는 백테스팅 루프에서 매 날짜별 포트폴리오 가치를 담은 `pd.Series`여야 한다. 기존 코드에 없으면 루프 내에서 `portfolio_values[date] = current_value` 형태로 수집해야 한다.

### Step 3: 테스트 재실행 — sprint5 신규 필드 테스트 통과 확인

```bash
pytest tests/test_backtester.py::TestBacktestResult::test_sprint5_신규_필드_존재 -v
pytest tests/test_backtester.py::TestBacktestResult::test_sharpe_ratio_타입은_float -v
```

예상 결과: PASSED

### Step 4: 전체 backtester 테스트 통과 확인

```bash
pytest tests/test_backtester.py -v
```

### Step 5: 커밋

```bash
git add engine/backtester.py
git commit -m "기능: BacktestResult에 Sharpe Ratio, Calmar Ratio, 연환산 수익률 추가"
```

---

## Task 5: engine/result_exporter.py 및 main.py --output 옵션

**목표:** 백테스팅 결과와 거래 내역을 CSV로 저장하는 모듈을 만들고, `main.py`에 `--output` 옵션을 추가한다.

**파일:**
- 생성: `engine/result_exporter.py`
- 수정: `main.py`

### Step 1: `engine/result_exporter.py` 작성

```python
"""
백테스팅 결과를 CSV 파일로 저장하는 모듈.

사용 예시:
    exporter = ResultExporter(output_dir="results/")
    exporter.save(code="005930", result=backtest_result, trades=trade_list)
"""
import csv
import os
from dataclasses import asdict
from pathlib import Path
from typing import List, Dict, Any

from engine.backtester import BacktestResult


class ResultExporter:
    """백테스팅 결과 및 거래 내역을 CSV로 저장하는 클래스."""

    def __init__(self, output_dir: str = "results/"):
        """
        Args:
            output_dir: CSV 파일을 저장할 디렉토리 경로.
                        존재하지 않으면 자동 생성된다.
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save(
        self,
        code: str,
        result: BacktestResult,
        trades: List[Dict[str, Any]] = None,
    ) -> str:
        """
        백테스팅 결과를 CSV로 저장한다.

        Args:
            code:   종목 코드 (파일명에 사용됨)
            result: BacktestResult 인스턴스
            trades: 거래 내역 리스트 (선택, 없으면 요약만 저장)

        Returns:
            저장된 파일의 절대 경로 문자열
        """
        filepath = self.output_dir / f"{code}_backtest.csv"
        self._write_summary(filepath, code, result)
        if trades:
            trades_filepath = self.output_dir / f"{code}_trades.csv"
            self._write_trades(trades_filepath, trades)
        return str(filepath.resolve())

    def _write_summary(self, filepath: Path, code: str, result: BacktestResult) -> None:
        """결과 요약을 CSV로 저장한다."""
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["항목", "값"])
            writer.writerow(["종목코드", code])
            writer.writerow(["총 수익률", f"{result.total_return:.4f}"])
            writer.writerow(["연환산 수익률", f"{result.annualized_return:.4f}"])
            writer.writerow(["최대 낙폭", f"{result.max_drawdown:.4f}"])
            writer.writerow(["Sharpe Ratio", f"{result.sharpe_ratio:.4f}"])
            writer.writerow(["Calmar Ratio", f"{result.calmar_ratio:.4f}"])
            writer.writerow(["거래 횟수", result.trade_count])
            writer.writerow(["승률", f"{result.win_rate:.4f}"])
            writer.writerow(["최종 자본", f"{result.final_capital:.0f}"])

    def _write_trades(self, filepath: Path, trades: List[Dict[str, Any]]) -> None:
        """거래 내역을 CSV로 저장한다."""
        if not trades:
            return
        fieldnames = list(trades[0].keys())
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(trades)
```

### Step 2: `main.py`에 `--output` 옵션 추가

`argparse` 파서에 다음 인수를 추가한다:

```python
parser.add_argument(
    "--output",
    type=str,
    default=None,
    help="백테스팅 결과 CSV를 저장할 디렉토리 경로 (예: results/)",
)
```

백테스팅 결과 출력 직후, `--output`이 지정된 경우 저장 로직을 추가한다:

```python
if args.output:
    from engine.result_exporter import ResultExporter
    exporter = ResultExporter(output_dir=args.output)
    saved_path = exporter.save(
        code=code,
        result=result,
        trades=getattr(result, "trades", None),
    )
    print(f"  결과 저장 완료: {saved_path}")
```

### Step 3: 실행 검증

```bash
python main.py --codes 005930 --output results/
```

예상 결과:
```
results/005930_backtest.csv 파일 생성
CSV 내용: 종목코드, 총 수익률, 연환산 수익률, Sharpe Ratio, Calmar Ratio, 최대 낙폭, 거래 횟수, 승률, 최종 자본
```

### Step 4: 커밋

```bash
git add engine/result_exporter.py main.py
git commit -m "기능: 백테스팅 결과 CSV 저장 모듈 및 --output 옵션 추가"
```

---

## Task 6: tests/test_strategy_generator.py

**목표:** 전략 생성기(`ai/strategy_generator.py`)가 파일을 올바르게 저장하고, 문법 오류 코드를 거부하며, 이력 파일을 생성하는지 검증한다.

**파일:**
- 생성: `tests/test_strategy_generator.py`

### Step 1: `tests/test_strategy_generator.py` 작성

```python
"""
전략 생성기(ai/strategy_generator.py) 단위 테스트.
실제 Claude API 호출 없이 파일 저장/로드/폴백 로직만 검증한다.
"""
import pytest
import os
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

from ai.strategy_generator import StrategyGenerator


VALID_STRATEGY_CODE = '''
import pandas as pd

def generate_signals(df: pd.DataFrame) -> pd.Series:
    """테스트용 더미 전략."""
    signals = pd.Series(0, index=df.index)
    signals.iloc[0] = 1
    signals.iloc[-1] = -1
    return signals
'''

INVALID_SYNTAX_CODE = '''
def generate_signals(df)
    return None  # SyntaxError: 콜론 누락
'''


class TestStrategyGenerator:
    """전략 생성기 파일 저장/검증 테스트."""

    @pytest.fixture
    def temp_strategies_dir(self, tmp_path):
        """임시 strategies 디렉토리 fixture."""
        strategies_dir = tmp_path / "strategies"
        strategies_dir.mkdir()
        (strategies_dir / "history").mkdir()
        return strategies_dir

    @pytest.fixture
    def generator(self, temp_strategies_dir):
        """임시 디렉토리를 사용하는 StrategyGenerator fixture."""
        return StrategyGenerator(strategies_dir=str(temp_strategies_dir))

    def test_유효한_코드_파일_저장(self, generator, temp_strategies_dir):
        """유효한 코드를 strategy_{code}.py로 저장해야 한다."""
        generator.save_strategy("005930", VALID_STRATEGY_CODE)

        saved_file = temp_strategies_dir / "strategy_005930.py"
        assert saved_file.exists(), "전략 파일이 생성되지 않았음"

    def test_저장된_파일_내용_일치(self, generator, temp_strategies_dir):
        """저장된 파일 내용이 원본 코드와 일치해야 한다."""
        generator.save_strategy("005930", VALID_STRATEGY_CODE)

        saved_file = temp_strategies_dir / "strategy_005930.py"
        content = saved_file.read_text(encoding="utf-8")
        assert "generate_signals" in content

    def test_문법_오류_코드_거부(self, generator):
        """문법 오류가 있는 코드는 저장하지 않고 예외를 발생시켜야 한다."""
        with pytest.raises((SyntaxError, ValueError)):
            generator.save_strategy("005930", INVALID_SYNTAX_CODE)

    def test_이력_파일_생성(self, generator, temp_strategies_dir):
        """기존 전략이 있을 때 새 전략 저장 시 이력 파일을 생성해야 한다."""
        # 첫 번째 저장
        generator.save_strategy("005930", VALID_STRATEGY_CODE)
        # 두 번째 저장 (이력 생성 예상)
        generator.save_strategy("005930", VALID_STRATEGY_CODE + "\n# v2")

        history_dir = temp_strategies_dir / "history"
        history_files = list(history_dir.glob("strategy_005930_v*.py"))
        assert len(history_files) >= 1, "이력 파일이 생성되지 않았음"
```

### Step 2: 테스트 실행

```bash
pytest tests/test_strategy_generator.py -v
```

예상 결과: `StrategyGenerator`의 `strategies_dir` 파라미터 지원 여부에 따라 통과/실패 결정

### Step 3: 커밋

```bash
git add tests/test_strategy_generator.py
git commit -m "테스트: 전략 생성기 단위 테스트 추가"
```

---

## Task 7: tests/test_multi_runner.py

**목표:** 멀티 러너가 단일/복수 종목을 처리하고, 한 종목 실패가 다른 종목에 영향을 주지 않음을 검증한다.

**파일:**
- 생성: `tests/test_multi_runner.py`

### Step 1: `tests/test_multi_runner.py` 작성

```python
"""
멀티 러너(engine/multi_runner.py) 단위 테스트.
진화 루프(evolution.py)를 Mock으로 대체하여 네트워크/API 호출 없이 검증한다.
"""
import pytest
from unittest.mock import patch, MagicMock
from engine.multi_runner import MultiRunner


def _make_mock_result(code: str, total_return: float = 0.05):
    """테스트용 Mock BacktestResult 생성 헬퍼."""
    mock = MagicMock()
    mock.total_return = total_return
    mock.max_drawdown = -0.1
    mock.trade_count = 10
    mock.win_rate = 0.6
    mock.sharpe_ratio = 1.2
    mock.annualized_return = 0.08
    return mock


class TestMultiRunner:
    """MultiRunner 기본 동작 테스트."""

    @patch("engine.multi_runner.run_evolution")
    def test_단일_종목_실행(self, mock_evolve):
        """단일 종목을 실행하면 해당 종목 결과가 반환되어야 한다."""
        mock_evolve.return_value = _make_mock_result("005930")

        runner = MultiRunner()
        results = runner.run(codes=["005930"], generations=1)

        assert "005930" in results
        mock_evolve.assert_called_once()

    @patch("engine.multi_runner.run_evolution")
    def test_복수_종목_모두_반환(self, mock_evolve):
        """복수 종목 실행 시 모든 종목의 결과가 딕셔너리에 포함되어야 한다."""
        mock_evolve.side_effect = [
            _make_mock_result("005930"),
            _make_mock_result("000660"),
        ]

        runner = MultiRunner()
        results = runner.run(codes=["005930", "000660"], generations=1)

        assert "005930" in results
        assert "000660" in results
        assert len(results) == 2

    @patch("engine.multi_runner.run_evolution")
    def test_한_종목_실패_시_나머지_정상(self, mock_evolve):
        """한 종목이 예외를 발생시켜도 나머지 종목은 결과를 반환해야 한다."""
        mock_evolve.side_effect = [
            Exception("AI API 오류"),
            _make_mock_result("000660"),
        ]

        runner = MultiRunner()
        results = runner.run(codes=["005930", "000660"], generations=1)

        # 실패한 종목은 None 또는 오류 표시, 성공 종목은 정상 결과
        assert "000660" in results
        assert results["000660"] is not None

    @patch("engine.multi_runner.run_evolution")
    def test_종목_수_상한_초과_예외(self, mock_evolve):
        """최대 종목 수(10개) 초과 시 ValueError를 발생시켜야 한다."""
        codes = [f"00{str(i).zfill(4)}" for i in range(11)]  # 11개

        runner = MultiRunner(max_codes=10)
        with pytest.raises(ValueError, match="최대"):
            runner.run(codes=codes, generations=1)
```

### Step 2: 테스트 실행

```bash
pytest tests/test_multi_runner.py -v
```

예상 결과: `engine.multi_runner.run_evolution` patch 경로가 실제 import 경로와 다를 경우 수정 필요

### Step 3: 커밋

```bash
git add tests/test_multi_runner.py
git commit -m "테스트: 멀티 러너 단위 테스트 추가"
```

---

## Task 8: scripts/daily_evolve.py — 자동 스케줄링 배치 스크립트

**목표:** 환경변수에서 종목 코드를 읽어 매일 자동으로 진화를 실행하고, 결과를 로그 파일로 저장하는 배치 스크립트를 만든다.

**파일:**
- 생성: `scripts/daily_evolve.py`

### Step 1: `scripts/daily_evolve.py` 작성

```python
"""
매일 장 마감 후 자동 진화 실행 배치 스크립트.

사용 방법:
    1. 환경변수 설정:
       export EVOLVE_CODES="005930,000660,035420"
       export EVOLVE_GENERATIONS=3         # 선택, 기본값 3
       export EVOLVE_OUTPUT_DIR="results/" # 선택, 기본값 results/
       export ANTHROPIC_API_KEY="sk-..."   # 필수

    2. 직접 실행:
       python scripts/daily_evolve.py

    3. cron 등록 예시 (매일 오후 4시 실행):
       0 16 * * 1-5 /usr/bin/python /path/to/scripts/daily_evolve.py >> /var/log/evolve.log 2>&1
"""
import os
import sys
import logging
from datetime import datetime
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가 (scripts/에서 실행 시 필요)
_PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

from utils.stock_code import parse_stock_codes
from engine.multi_runner import MultiRunner
from engine.result_exporter import ResultExporter


def _setup_logging(log_dir: str = "logs/") -> logging.Logger:
    """로거를 설정하고 반환한다."""
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    today = datetime.now().strftime("%Y-%m-%d")
    log_file = log_path / f"daily_evolve_{today}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(str(log_file), encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger(__name__)


def main():
    """배치 스크립트 메인 함수."""
    logger = _setup_logging()
    logger.info("=== 자동 진화 배치 시작 ===")

    # 환경변수에서 설정 읽기
    raw_codes = os.environ.get("EVOLVE_CODES", "")
    generations = int(os.environ.get("EVOLVE_GENERATIONS", "3"))
    output_dir = os.environ.get("EVOLVE_OUTPUT_DIR", "results/")
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")

    if not api_key:
        logger.error("ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.")
        sys.exit(1)

    if not raw_codes:
        logger.error("EVOLVE_CODES 환경변수가 설정되지 않았습니다. 예: export EVOLVE_CODES='005930,000660'")
        sys.exit(1)

    try:
        codes = parse_stock_codes(raw_codes)
    except ValueError as e:
        logger.error(f"종목 코드 파싱 오류: {e}")
        sys.exit(1)

    logger.info(f"대상 종목: {codes}")
    logger.info(f"진화 세대 수: {generations}")
    logger.info(f"결과 저장 경로: {output_dir}")

    runner = MultiRunner()
    exporter = ResultExporter(output_dir=output_dir)
    success_count = 0
    fail_count = 0

    for code in codes:
        try:
            logger.info(f"[{code}] 진화 시작...")
            results = runner.run(codes=[code], generations=generations)
            result = results.get(code)

            if result:
                saved_path = exporter.save(code=code, result=result)
                logger.info(
                    f"[{code}] 완료 — "
                    f"수익률: {result.total_return:.2%}, "
                    f"Sharpe: {result.sharpe_ratio:.2f}, "
                    f"저장: {saved_path}"
                )
                success_count += 1
            else:
                logger.warning(f"[{code}] 결과 없음 (진화 실패)")
                fail_count += 1

        except Exception as e:
            logger.error(f"[{code}] 오류 발생: {e}")
            fail_count += 1

    logger.info(f"=== 배치 완료 — 성공: {success_count}개, 실패: {fail_count}개 ===")
    sys.exit(0 if fail_count == 0 else 1)


if __name__ == "__main__":
    main()
```

### Step 2: 실행 검증 (API 키 미설정 시 오류 메시지 확인)

```bash
python scripts/daily_evolve.py
```

예상 결과:
```
[ERROR] ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.
```

### Step 3: 환경변수 설정 후 검증

```bash
export EVOLVE_CODES="005930"
export EVOLVE_GENERATIONS=1
export ANTHROPIC_API_KEY="sk-test"
python scripts/daily_evolve.py
```

예상 결과: `logs/daily_evolve_{오늘날짜}.log` 파일 생성 확인

### Step 4: 커밋

```bash
git add scripts/daily_evolve.py
git commit -m "기능: 자동 진화 배치 스크립트 추가 (daily_evolve.py)"
```

---

## Task 9: 전체 테스트 통합 실행 및 최종 검증

**목표:** 모든 테스트를 한 번에 실행하여 통과를 확인하고, 최종 상태를 커밋한다.

**파일:**
- 없음 (기존 파일 검증만)

### Step 1: 전체 테스트 실행

```bash
pytest tests/ -v --tb=short
```

예상 결과:
```
tests/test_stock_code.py         .... PASSED (7개)
tests/test_backtester.py         .... PASSED (9개)
tests/test_data_fetcher.py       .... PASSED (5개)
tests/test_strategy_generator.py .... PASSED (4개)
tests/test_multi_runner.py       .... PASSED (4개)
```

### Step 2: `--output` 옵션 통합 검증

```bash
python main.py --codes 005930 --output results/
```

예상 결과:
```
결과 저장 완료: .../results/005930_backtest.csv
```

```bash
cat results/005930_backtest.csv
```

예상 내용:
```
항목,값
종목코드,005930
총 수익률,...
연환산 수익률,...
최대 낙폭,...
Sharpe Ratio,...
Calmar Ratio,...
거래 횟수,...
승률,...
최종 자본,...
```

### Step 3: BacktestResult 신규 필드 콘솔 출력 확인

`main.py`에서 `result` 출력 부분에 신규 필드가 포함되도록 수정 여부 확인:

```python
print(f"  Sharpe Ratio      : {result.sharpe_ratio:.4f}")
print(f"  Calmar Ratio      : {result.calmar_ratio:.4f}")
print(f"  연환산 수익률     : {result.annualized_return:.2%}")
```

### Step 4: 최종 커밋

```bash
git add -A
git commit -m "Sprint 5 완료: 통합 테스트 스위트, CSV 저장, Sharpe/Calmar/연환산 수익률, 배치 스크립트"
```

---

## Playwright MCP 검증 시나리오

> Sprint 5는 CLI/백엔드 중심이므로 Playwright 검증 대상 아님. 대신 아래 CLI 검증 수행.

```bash
# 1. 전체 테스트 통과 확인
pytest tests/ -v

# 2. --output 옵션으로 CSV 저장 확인
python main.py --codes 005930 --output results/
ls results/

# 3. BacktestResult 신규 지표 콘솔 출력 확인
python main.py --codes 005930
# -> "Sharpe Ratio", "Calmar Ratio", "연환산 수익률" 항목 출력 확인

# 4. 배치 스크립트 오류 메시지 확인 (API 키 없음)
python scripts/daily_evolve.py
# -> "[ERROR] ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다." 출력 확인

# 5. 복수 종목 --output 확인
python main.py --codes 005930,000660 --output results/
ls results/
# -> 005930_backtest.csv, 000660_backtest.csv 둘 다 생성 확인
```

---

## 예상 산출물

| 파일 | 유형 | 내용 |
|------|------|------|
| `pytest.ini` | 신규 | pytest 실행 설정 |
| `tests/__init__.py` | 신규 | 테스트 패키지 마커 |
| `tests/conftest.py` | 신규 | 공통 fixture (sample_price_df, flat_price_df) |
| `tests/test_stock_code.py` | 신규 | 종목 코드 검증 7개 테스트 |
| `tests/test_backtester.py` | 신규 | 백테스팅 엔진 9개 테스트 |
| `tests/test_data_fetcher.py` | 신규 | 데이터 수집 Mock 5개 테스트 |
| `tests/test_strategy_generator.py` | 신규 | 전략 생성기 4개 테스트 |
| `tests/test_multi_runner.py` | 신규 | 멀티 러너 4개 테스트 |
| `engine/result_exporter.py` | 신규 | CSV 저장 모듈 |
| `engine/backtester.py` | 수정 | BacktestResult 확장 (sharpe, calmar, annualized) |
| `main.py` | 수정 | `--output` 옵션, 신규 지표 출력 |
| `scripts/daily_evolve.py` | 신규 | 자동 진화 배치 스크립트 |

---

## 기술 참고사항

### Sharpe Ratio 계산 공식
```
일별 초과 수익률 = 일별 수익률 - 0 (무위험 수익률 0% 가정)
Sharpe = mean(일별 초과 수익률) / std(일별 초과 수익률) * sqrt(252)
```

### Calmar Ratio 계산 공식
```
Calmar = 연환산 수익률 / |최대 낙폭|
최대 낙폭이 0이면 Calmar = 0 (분모 0 방지)
```

### 연환산 수익률 (CAGR) 계산 공식
```
CAGR = (최종 자본 / 초기 자본) ^ (252 / 총 거래일 수) - 1
```

### pytest Mock 경로 규칙
- `patch("utils.data_fetcher.fdr.DataReader")`: `utils/data_fetcher.py` 파일 내 `import FinanceDataReader as fdr` 후 사용하는 `fdr.DataReader`를 Mock
- 실제 import 구조에 따라 경로가 달라지므로 `data_fetcher.py` 상단 import 확인 필수

### KRX 수수료/세금 상수 (기준값)
```python
COMMISSION_RATE = 0.00015  # 0.015% (매수/매도 각각)
TAX_RATE = 0.002           # 0.2% (매도 시)
PRICE_LIMIT = 0.30         # 상하한가 30%
TRADING_DAYS = 252         # 연간 거래일 수
```
