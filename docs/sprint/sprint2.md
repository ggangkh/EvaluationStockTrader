# Sprint 2 구현 계획: AI 전략 생성 엔진

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Claude API를 사용하여 종목별 최적 매매 전략 코드를 자동 생성하고, 세대별 진화 루프를 통해 수익률을 개선하는 AI 전략 생성 엔진을 구축한다.

**Architecture:** `engine/evolution.py`가 진화 루프의 오케스트레이터 역할을 하며, `utils/stock_analyzer.py`(종목 특성 분석) → `ai/claude_client.py`(AI 코드 생성 요청) → `ai/strategy_generator.py`(전략 파일 저장) → `engine/strategy_loader.py`(동적 임포트) → `engine/backtester.py`(성과 평가) 순서로 단방향 호출한다. `main.py`에 `--evolve` 옵션을 추가하여 CLI에서 진화 루프를 실행한다.

**Tech Stack:** Python 3.10+, anthropic SDK, FinanceDataReader, pandas, importlib, json

---

## 스프린트 개요

| 항목 | 내용 |
|------|------|
| 스프린트 번호 | Sprint 2 |
| 기간 | 2026-03-13 ~ 2026-03-26 (2주) |
| Phase | Phase 2 - AI 전략 생성 엔진 |
| 목표 마일스톤 | M2 - CLI로 종목별 AI 전략 자동 생성 |
| 팀 규모 | 1-2명 |
| 브랜치 | sprint2 |

## 스프린트 목표

`python main.py --codes 005930 --evolve --generations 3` 명령 한 줄로 삼성전자에 대해 3세대 AI 전략 진화를 실행하고, 각 세대의 수익률 변화를 콘솔에 출력한다. 진화가 완료되면 `strategies/strategy_005930.py`가 자동 생성되고, 진화 이력이 `logs/evolution_005930.json`에 저장된다.

## 완료 기준 (Definition of Done)

- ⬜ `python main.py --codes 005930 --evolve --generations 3` 실행 시 3세대 진화 완료 (ANTHROPIC_API_KEY 필요 — 수동 검증 필요)
- ⬜ `strategies/strategy_005930.py` 파일이 자동 생성됨 (진화 실행 후 확인 필요)
- ⬜ 각 세대별 수익률이 콘솔에 출력됨 (개선 여부 표시) (진화 실행 후 확인 필요)
- ⬜ 진화 이력이 `logs/evolution_005930.json`에 저장됨 (진화 실행 후 확인 필요)
- ✅ AI가 생성한 코드에 문법 오류가 있으면 자동 폴백 처리됨 (`ai/strategy_generator.py` compile() 검증 구현 확인)
- ✅ API 키(`ANTHROPIC_API_KEY`) 미설정 시 명확한 안내 메시지 출력 (`ANTHROPIC_API_KEY="" python main.py --codes 005930 --evolve` 검증 통과)
- ⬜ `strategies/history/strategy_005930_v1.py` 등 이전 전략 버전 파일이 보존됨 (진화 실행 후 확인 필요)
- ✅ 모든 함수에 한국어 docstring 포함 (코드 리뷰 확인)

## 구현 범위

### 포함 (In Scope)
- Claude API 클라이언트 (`ai/claude_client.py`)
- 종목 특성 분석 모듈 (`utils/stock_analyzer.py`)
- 전략 코드 생성기 (`ai/strategy_generator.py`)
- 동적 전략 임포터 (`engine/strategy_loader.py`)
- 진화 루프 오케스트레이터 (`engine/evolution.py`)
- `main.py`에 `--evolve`, `--generations` 옵션 추가

### 제외 (Out of Scope)
- Streamlit UI - Phase 3에서 구현
- 멀티 종목 병렬 처리 - Phase 4에서 구현
- 프롬프트 튜닝 자동화 - Could Have, 이번 스프린트 제외
- 복수 AI 모델 비교 - Won't Have

---

## 태스크 목록

| 태스크 ID | 태스크명 | 우선순위 | 예상 소요일 | 의존성 |
|-----------|---------|---------|------------|--------|
| T-01 | `ai/` 디렉토리 및 Claude API 클라이언트 | P0 (Critical) | 1.5일 | Sprint 1 완료 |
| T-02 | 종목 특성 분석 모듈 | P0 (Critical) | 1일 | Sprint 1 완료 |
| T-03 | 전략 코드 생성기 | P0 (Critical) | 1.5일 | T-01 |
| T-04 | 동적 전략 임포터 | P1 (High) | 1일 | T-03 |
| T-05 | 진화 루프 오케스트레이터 | P0 (Critical) | 2.5일 | T-02, T-03, T-04 |
| T-06 | main.py 진화 모드 추가 | P1 (High) | 0.5일 | T-05 |

**총 예상 소요: 8일** (여유 포함 2주 스프린트 내 완료 가능)

---

## 기술적 구현 세부 사항

### Task 1: `ai/` 디렉토리 및 Claude API 클라이언트

**Files:**
- Create: `ai/__init__.py`
- Create: `ai/claude_client.py`

**Step 1: `ai/` 디렉토리 생성**

```bash
mkdir -p ai
touch ai/__init__.py
```

**Step 2: `ai/claude_client.py` 구현**

```python
"""
Claude API를 사용한 전략 코드 생성 클라이언트.

환경변수 ANTHROPIC_API_KEY에서 API 키를 로드한다.
프롬프트에 종목 코드, 변동성, 최근 수익률 정보를 포함하여
generate_signals(df) 함수를 구현한 Python 코드를 요청한다.
"""
import os
import re
from typing import Optional

import anthropic


# 프롬프트 상수
_SYSTEM_PROMPT = """당신은 한국 주식 퀀트 전략 전문가입니다.
주어진 종목 분석 정보를 바탕으로 매매 전략을 Python 코드로 작성해주세요.

반드시 다음 인터페이스를 준수하세요:
- 함수명: generate_signals(df: pd.DataFrame) -> pd.Series
- 입력 df 컬럼: Open, High, Low, Close, Volume (인덱스: 날짜)
- 반환값: pd.Series (값: 1=매수, -1=매도, 0=홀드, 인덱스=날짜)

코드 작성 규칙:
- import pandas as pd 는 반드시 포함
- 함수 외부에 전역 상태 금지
- 복잡한 외부 라이브러리 사용 금지 (pandas, numpy만 허용)
- 코드 블록(```python ... ```)으로 감싸서 응답
"""

_USER_PROMPT_TEMPLATE = """종목 코드: {code}
기간: {start} ~ {end}

[종목 분석 정보]
{analysis_summary}

[이전 전략 성과]
{prev_performance}

위 정보를 바탕으로 이 종목에 최적화된 매매 전략 코드를 작성해주세요.
이전 전략의 문제점을 개선하고, 수익률을 높일 수 있는 전략을 제안해주세요.
"""


class ClaudeClient:
    """
    Claude API를 통해 전략 코드를 생성하는 클라이언트.

    Attributes:
        client: Anthropic SDK 클라이언트 인스턴스
        model: 사용할 Claude 모델 이름
        max_tokens: 응답 최대 토큰 수 (코드 생성이므로 충분히 확보)
    """

    def __init__(self, model: str = "claude-opus-4-5", max_tokens: int = 2048):
        """
        Claude API 클라이언트를 초기화한다.

        Args:
            model: 사용할 Claude 모델 (기본값: claude-opus-4-5)
            max_tokens: 응답 최대 토큰 수 (기본값: 2048)

        Raises:
            EnvironmentError: ANTHROPIC_API_KEY 환경변수가 설정되지 않은 경우
        """
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.\n"
                "설정 방법: export ANTHROPIC_API_KEY='your-api-key-here'"
            )
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens

    def generate_strategy_code(
        self,
        code: str,
        start: str,
        end: str,
        analysis_summary: str,
        prev_performance: str,
    ) -> str:
        """
        종목 분석 정보를 바탕으로 전략 코드를 생성한다.

        Args:
            code: 종목 코드 (6자리 숫자)
            start: 백테스팅 시작일 (YYYY-MM-DD)
            end: 백테스팅 종료일 (YYYY-MM-DD)
            analysis_summary: 종목 특성 분석 텍스트 (stock_analyzer.py 출력)
            prev_performance: 이전 세대 전략 성과 텍스트

        Returns:
            추출된 Python 코드 문자열 (generate_signals 함수 포함)

        Raises:
            ValueError: AI 응답에서 Python 코드 블록을 찾을 수 없는 경우
            anthropic.APIError: API 호출 실패 시
        """
        user_prompt = _USER_PROMPT_TEMPLATE.format(
            code=code,
            start=start,
            end=end,
            analysis_summary=analysis_summary,
            prev_performance=prev_performance,
        )

        message = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )

        response_text = message.content[0].text
        return self._extract_code(response_text)

    def _extract_code(self, response_text: str) -> str:
        """
        AI 응답 텍스트에서 Python 코드 블록을 추출한다.

        Args:
            response_text: Claude API 응답 전체 텍스트

        Returns:
            추출된 Python 코드 문자열

        Raises:
            ValueError: ```python 코드 블록이 없는 경우
        """
        pattern = r"```python\s*(.*?)\s*```"
        matches = re.findall(pattern, response_text, re.DOTALL)

        if not matches:
            raise ValueError(
                "AI 응답에서 Python 코드 블록을 찾을 수 없습니다. "
                f"응답 미리보기: {response_text[:200]}"
            )

        # 가장 긴 코드 블록 반환 (generate_signals 함수 포함 가능성 높음)
        return max(matches, key=len)


if __name__ == "__main__":
    # API 키 환경변수 설정 여부 확인
    import sys

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.")
        print("테스트를 건너뜁니다.")
        sys.exit(0)

    client = ClaudeClient()
    print("Claude API 클라이언트 초기화 성공")

    # 코드 추출 로직만 단위 테스트 (API 호출 없음)
    sample_response = '''
다음은 제안하는 전략 코드입니다:

```python
import pandas as pd


def generate_signals(df: pd.DataFrame) -> pd.Series:
    """RSI 기반 매매 전략."""
    close = df["Close"]
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, 1e-10)
    rsi = 100 - (100 / (1 + rs))
    signals = pd.Series(0, index=df.index, dtype=int)
    signals[rsi < 30] = 1   # 과매도 -> 매수
    signals[rsi > 70] = -1  # 과매수 -> 매도
    return signals
```
    '''

    extracted = client._extract_code(sample_response)
    assert "generate_signals" in extracted, "generate_signals 함수가 없습니다"
    assert "import pandas" in extracted, "pandas import가 없습니다"
    print("코드 추출 로직 검증 통과")
```

**Step 3: 즉시 실행하여 검증**

```bash
python ai/claude_client.py
```

Expected: `Claude API 클라이언트 초기화 성공` 및 `코드 추출 로직 검증 통과` 출력

**Step 4: 커밋**

```bash
git add ai/__init__.py ai/claude_client.py
git commit -m "feat: Claude API 클라이언트 구현 (코드 블록 추출 포함)"
```

---

### Task 2: 종목 특성 분석 모듈

**Files:**
- Create: `utils/stock_analyzer.py`

**Step 1: `utils/stock_analyzer.py` 구현**

```python
"""
종목 특성 분석 모듈.

FinanceDataReader로 수집한 일봉 데이터에서 변동성, 추세, 거래량 패턴을 계산하고
Claude AI 프롬프트에 포함할 종목 요약 텍스트를 생성한다.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class StockAnalysis:
    """
    종목 특성 분석 결과.

    Attributes:
        code: 종목 코드 (6자리)
        volatility_20d: 20일 연환산 변동성 (%)
        trend_direction: 추세 방향 ('상승', '하락', '횡보')
        trend_slope: 20일 이동평균 기울기 (단위: 원/일)
        avg_volume: 평균 거래량 (주)
        price_range_ratio: 최고가/최저가 비율 (변동폭 지표)
        recent_return_5d: 최근 5일 수익률 (%)
        recent_return_20d: 최근 20일 수익률 (%)
    """

    code: str
    volatility_20d: float
    trend_direction: str
    trend_slope: float
    avg_volume: float
    price_range_ratio: float
    recent_return_5d: float
    recent_return_20d: float

    def to_summary_text(self) -> str:
        """
        AI 프롬프트에 포함할 종목 특성 요약 텍스트를 반환한다.

        Returns:
            종목 특성을 서술한 한국어 텍스트
        """
        return (
            f"- 20일 연환산 변동성: {self.volatility_20d:.1f}%\n"
            f"- 추세: {self.trend_direction} (기울기: {self.trend_slope:+.0f}원/일)\n"
            f"- 평균 거래량: {self.avg_volume:,.0f}주\n"
            f"- 가격 변동폭(최고/최저): {self.price_range_ratio:.2f}배\n"
            f"- 최근 5일 수익률: {self.recent_return_5d:+.2f}%\n"
            f"- 최근 20일 수익률: {self.recent_return_20d:+.2f}%"
        )


def analyze_stock(code: str, df: pd.DataFrame) -> StockAnalysis:
    """
    종목 일봉 데이터를 분석하여 특성 지표를 계산한다.

    Args:
        code: 종목 코드 (6자리 숫자)
        df: 일봉 데이터 DataFrame (Close, Volume 컬럼 필요)
            - 인덱스: 날짜 (datetime, 오름차순 정렬)

    Returns:
        StockAnalysis: 종목 특성 분석 결과

    Raises:
        ValueError: df가 비어있거나 필수 컬럼이 없는 경우
        ValueError: 분석에 필요한 최소 데이터 행(20행) 미만인 경우
    """
    if df.empty:
        raise ValueError(f"종목 {code}의 데이터가 비어있습니다.")

    required = {"Close", "Volume"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"필수 컬럼 누락: {missing}")

    if len(df) < 20:
        raise ValueError(
            f"분석에 최소 20거래일 데이터가 필요합니다. "
            f"현재 데이터: {len(df)}거래일"
        )

    close = df["Close"]
    volume = df["Volume"]

    # 20일 연환산 변동성 (일간 수익률 표준편차 * sqrt(252))
    daily_returns = close.pct_change().dropna()
    volatility_20d = float(daily_returns.rolling(20).std().iloc[-1] * np.sqrt(252) * 100)

    # 추세: 20일 이동평균의 기울기로 판단
    sma_20 = close.rolling(20).mean().dropna()
    if len(sma_20) >= 2:
        # 선형 회귀 기울기 (단순 근사: 끝 - 시작 / 기간)
        trend_slope = float((sma_20.iloc[-1] - sma_20.iloc[-min(20, len(sma_20))]) / min(20, len(sma_20)))
    else:
        trend_slope = 0.0

    if trend_slope > 50:
        trend_direction = "상승"
    elif trend_slope < -50:
        trend_direction = "하락"
    else:
        trend_direction = "횡보"

    # 평균 거래량 (최근 20일)
    avg_volume = float(volume.tail(20).mean())

    # 가격 변동폭 (전체 기간 최고가 / 최저가)
    price_max = float(close.max())
    price_min = float(close.min())
    price_range_ratio = price_max / price_min if price_min > 0 else 1.0

    # 최근 수익률
    recent_return_5d = float((close.iloc[-1] / close.iloc[-min(6, len(close))] - 1) * 100)
    recent_return_20d = float((close.iloc[-1] / close.iloc[-min(21, len(close))] - 1) * 100)

    return StockAnalysis(
        code=code,
        volatility_20d=volatility_20d,
        trend_direction=trend_direction,
        trend_slope=trend_slope,
        avg_volume=avg_volume,
        price_range_ratio=price_range_ratio,
        recent_return_5d=recent_return_5d,
        recent_return_20d=recent_return_20d,
    )


if __name__ == "__main__":
    import numpy as np

    # 단위 검증: 임의 데이터로 분석 결과 형태 확인
    dates = pd.date_range("2024-01-01", periods=60, freq="B")
    prices = np.linspace(70000, 90000, 60) + np.random.normal(0, 500, 60)
    df_test = pd.DataFrame({
        "Close": prices,
        "Volume": np.random.randint(500000, 2000000, 60),
        "Open": prices,
        "High": prices * 1.01,
        "Low": prices * 0.99,
    }, index=dates)

    analysis = analyze_stock("005930", df_test)
    print(analysis.to_summary_text())
    assert analysis.volatility_20d > 0, "변동성은 양수여야 합니다"
    assert analysis.trend_direction in ("상승", "하락", "횡보"), "추세 방향 값 오류"
    assert analysis.avg_volume > 0, "평균 거래량은 양수여야 합니다"
    print("종목 분석 검증 통과")
```

**Step 2: 즉시 실행하여 검증**

```bash
python utils/stock_analyzer.py
```

Expected: 종목 분석 텍스트 출력 및 `종목 분석 검증 통과`

**Step 3: 커밋**

```bash
git add utils/stock_analyzer.py
git commit -m "feat: 종목 특성 분석 모듈 구현 (변동성/추세/거래량)"
```

---

### Task 3: 전략 코드 생성기

**Files:**
- Create: `ai/strategy_generator.py`

**Step 1: `ai/strategy_generator.py` 구현**

```python
"""
AI가 생성한 전략 코드를 파일로 저장하는 전략 코드 생성기.

생성된 코드의 문법을 compile()로 사전 검증하며,
이전 전략은 strategies/history/ 디렉토리에 버전 이력으로 보존한다.
"""
import os
import shutil
from pathlib import Path
from typing import Optional


# 전략 파일 저장 경로 상수
STRATEGIES_DIR = Path("strategies")
HISTORY_DIR = STRATEGIES_DIR / "history"

# AI 생성 전략 파일 헤더 (인터페이스 명시)
_FILE_HEADER = '''"""
종목 코드 {code} 자동 생성 전략 (세대 {generation}).

이 파일은 AI(Claude)가 자동 생성한 코드입니다.
수동 편집 시 다음 진화 세대에서 덮어쓸 수 있습니다.

인터페이스:
    generate_signals(df: pd.DataFrame) -> pd.Series
    - 반환값: 1=매수, -1=매도, 0=홀드
"""
'''


def validate_code_syntax(code: str) -> bool:
    """
    Python 코드의 문법을 compile()로 사전 검증한다.

    Args:
        code: 검증할 Python 코드 문자열

    Returns:
        True이면 문법 정상, False이면 문법 오류

    Note:
        compile()은 문법만 검증하며, 런타임 오류(NameError 등)는 검출 불가.
    """
    try:
        compile(code, "<string>", "exec")
        return True
    except SyntaxError:
        return False


def _check_has_generate_signals(code: str) -> bool:
    """
    코드에 generate_signals 함수 정의가 있는지 확인한다.

    Args:
        code: 검사할 Python 코드 문자열

    Returns:
        True이면 함수 정의 존재, False이면 없음
    """
    return "def generate_signals" in code


def save_strategy(
    code: str,
    strategy_code: str,
    generation: int,
) -> Path:
    """
    AI가 생성한 전략 코드를 strategies/strategy_{code}.py로 저장한다.

    저장 전 다음 순서로 처리한다:
    1. 코드 문법 검증 (compile())
    2. generate_signals 함수 정의 확인
    3. 기존 전략 파일이 있으면 history/에 버전 이력으로 백업
    4. 새 전략 파일 저장

    Args:
        code: 종목 코드 (6자리 숫자)
        strategy_code: AI가 생성한 Python 코드 문자열
        generation: 현재 진화 세대 번호 (1부터 시작)

    Returns:
        저장된 전략 파일 경로 (Path 객체)

    Raises:
        ValueError: 코드 문법 오류가 있는 경우
        ValueError: generate_signals 함수가 없는 경우
    """
    # 1. 문법 검증
    if not validate_code_syntax(strategy_code):
        raise ValueError(
            f"종목 {code} 세대 {generation} 전략 코드에 문법 오류가 있습니다."
        )

    # 2. 인터페이스 확인
    if not _check_has_generate_signals(strategy_code):
        raise ValueError(
            f"종목 {code} 세대 {generation} 전략 코드에 "
            "generate_signals 함수가 없습니다."
        )

    # 3. 디렉토리 생성
    STRATEGIES_DIR.mkdir(exist_ok=True)
    HISTORY_DIR.mkdir(exist_ok=True)

    target_path = STRATEGIES_DIR / f"strategy_{code}.py"

    # 4. 기존 파일 버전 이력으로 백업
    if target_path.exists():
        version = generation - 1  # 현재 파일은 이전 세대 버전
        history_path = HISTORY_DIR / f"strategy_{code}_v{version}.py"
        shutil.copy2(target_path, history_path)

    # 5. 새 전략 파일 저장 (헤더 + 코드)
    header = _FILE_HEADER.format(code=code, generation=generation)
    full_content = header + "\n" + strategy_code

    target_path.write_text(full_content, encoding="utf-8")
    return target_path


def get_latest_version(code: str) -> int:
    """
    특정 종목의 현재까지 저장된 최신 버전 번호를 반환한다.

    Args:
        code: 종목 코드 (6자리 숫자)

    Returns:
        최신 버전 번호 (0이면 이력 없음)
    """
    if not HISTORY_DIR.exists():
        return 0

    pattern = f"strategy_{code}_v*.py"
    history_files = list(HISTORY_DIR.glob(pattern))

    if not history_files:
        return 0

    versions = []
    for f in history_files:
        # strategy_{code}_v{N}.py 에서 N 추출
        stem = f.stem  # "strategy_005930_v2"
        try:
            version = int(stem.split("_v")[-1])
            versions.append(version)
        except (ValueError, IndexError):
            continue

    return max(versions) if versions else 0


if __name__ == "__main__":
    # 단위 검증
    valid_code = """
import pandas as pd


def generate_signals(df: pd.DataFrame) -> pd.Series:
    \"\"\"단순 매수 전략 (테스트용).\"\"\"
    return pd.Series(0, index=df.index, dtype=int)
"""

    invalid_syntax = "def generate_signals(df: this is not valid python"
    no_interface = "import pandas as pd\nx = 1"

    # 문법 검증 테스트
    assert validate_code_syntax(valid_code) is True, "유효한 코드가 실패로 판정됨"
    assert validate_code_syntax(invalid_syntax) is False, "무효한 코드가 성공으로 판정됨"
    assert _check_has_generate_signals(valid_code) is True
    assert _check_has_generate_signals(no_interface) is False
    print("코드 검증 로직 테스트 통과")

    # 파일 저장 테스트
    test_path = save_strategy("999999", valid_code, generation=1)
    assert test_path.exists(), "전략 파일이 생성되지 않았습니다"
    assert "generate_signals" in test_path.read_text(encoding="utf-8")
    print(f"전략 파일 저장 테스트 통과: {test_path}")

    # 2세대 저장 -> 1세대 이력 확인
    save_strategy("999999", valid_code, generation=2)
    history_file = HISTORY_DIR / "strategy_999999_v1.py"
    assert history_file.exists(), "이력 파일이 생성되지 않았습니다"
    print(f"버전 이력 저장 테스트 통과: {history_file}")

    # 테스트 파일 정리
    test_path.unlink(missing_ok=True)
    history_file.unlink(missing_ok=True)
    print("전략 코드 생성기 검증 통과")
```

**Step 2: 즉시 실행하여 검증**

```bash
python ai/strategy_generator.py
```

Expected: 모든 테스트 통과 메시지 출력

**Step 3: 커밋**

```bash
git add ai/strategy_generator.py
git commit -m "feat: 전략 코드 생성기 구현 (문법 검증, 버전 이력 관리)"
```

---

### Task 4: 동적 전략 임포터

**Files:**
- Create: `engine/strategy_loader.py`

**Step 1: `engine/strategy_loader.py` 구현**

```python
"""
종목별 전략 파일을 런타임에 동적으로 로드하는 모듈.

importlib를 사용하여 strategies/strategy_{code}.py를 동적으로 임포트한다.
전략 파일이 없거나 로딩에 실패하면 기본 전략(strategy_default.py)으로 폴백한다.
"""
import importlib.util
import sys
from pathlib import Path
from typing import Callable

import pandas as pd


# 기본 전략 경로 (폴백용)
DEFAULT_STRATEGY_PATH = Path("strategies/strategy_default.py")
STRATEGIES_DIR = Path("strategies")


def load_strategy(code: str) -> Callable[[pd.DataFrame], pd.Series]:
    """
    종목 코드에 해당하는 전략 파일을 동적으로 로드한다.

    로딩 우선순위:
    1. strategies/strategy_{code}.py (종목별 AI 생성 전략)
    2. strategies/strategy_default.py (기본 이동평균 교차 전략, 폴백)

    Args:
        code: 종목 코드 (6자리 숫자)

    Returns:
        generate_signals 함수 (df: pd.DataFrame) -> pd.Series

    Note:
        - 종목별 전략 파일 로딩 실패 시 기본 전략을 사용하고 경고 메시지를 출력한다.
        - 기본 전략 로딩도 실패하면 RuntimeError를 발생시킨다.
    """
    strategy_path = STRATEGIES_DIR / f"strategy_{code}.py"

    # 1차 시도: 종목별 전략 파일
    if strategy_path.exists():
        try:
            generate_signals = _load_module_function(
                str(strategy_path),
                module_name=f"strategy_{code}",
                function_name="generate_signals",
            )
            return generate_signals
        except Exception as e:
            print(
                f"  [경고] strategy_{code}.py 로딩 실패: {e}\n"
                f"  기본 전략(strategy_default.py)으로 폴백합니다."
            )

    # 2차 시도: 기본 전략 폴백
    if DEFAULT_STRATEGY_PATH.exists():
        try:
            generate_signals = _load_module_function(
                str(DEFAULT_STRATEGY_PATH),
                module_name="strategy_default",
                function_name="generate_signals",
            )
            return generate_signals
        except Exception as e:
            raise RuntimeError(
                f"기본 전략(strategy_default.py) 로딩도 실패했습니다: {e}"
            )

    raise RuntimeError(
        f"전략 파일을 찾을 수 없습니다: {strategy_path}, {DEFAULT_STRATEGY_PATH}"
    )


def _load_module_function(
    file_path: str,
    module_name: str,
    function_name: str,
) -> Callable:
    """
    Python 파일에서 특정 함수를 동적으로 로드한다.

    Args:
        file_path: Python 파일 경로
        module_name: 모듈에 부여할 이름 (sys.modules 등록용)
        function_name: 로드할 함수 이름

    Returns:
        로드된 함수 객체

    Raises:
        ImportError: 파일 로딩 실패 시
        AttributeError: 함수가 존재하지 않을 때
    """
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"모듈 스펙 생성 실패: {file_path}")

    module = importlib.util.module_from_spec(spec)

    # 기존 모듈 캐시 제거 (재로딩 시 최신 파일 반영)
    if module_name in sys.modules:
        del sys.modules[module_name]

    sys.modules[module_name] = module
    spec.loader.exec_module(module)

    if not hasattr(module, function_name):
        raise AttributeError(
            f"{file_path}에 {function_name} 함수가 없습니다."
        )

    return getattr(module, function_name)


if __name__ == "__main__":
    # 단위 검증: 기본 전략 로딩 확인
    import numpy as np

    generate_fn = load_strategy("005930")  # AI 전략 없으면 기본 전략으로 폴백
    print(f"로드된 전략 함수: {generate_fn.__module__}.{generate_fn.__name__}")

    # 로드된 함수로 시그널 생성 테스트
    dates = pd.date_range("2024-01-01", periods=60, freq="B")
    prices = np.linspace(70000, 80000, 60)
    df_test = pd.DataFrame({
        "Close": prices,
        "Open": prices,
        "High": prices * 1.01,
        "Low": prices * 0.99,
        "Volume": [1_000_000] * 60,
    }, index=dates)

    signals = generate_fn(df_test)
    assert len(signals) == len(df_test), "시그널 길이 불일치"
    assert set(signals.unique()).issubset({-1, 0, 1}), "시그널 값 범위 오류"
    print("동적 전략 임포터 검증 통과")
```

**Step 2: 즉시 실행하여 검증**

```bash
python engine/strategy_loader.py
```

Expected: 기본 전략으로 폴백 후 `동적 전략 임포터 검증 통과`

**Step 3: 커밋**

```bash
git add engine/strategy_loader.py
git commit -m "feat: importlib 기반 동적 전략 임포터 구현 (폴백 처리 포함)"
```

---

### Task 5: 진화 루프 오케스트레이터

**Files:**
- Create: `engine/evolution.py`
- Create: `logs/` 디렉토리

**Step 1: `logs/` 디렉토리 생성**

```bash
mkdir -p logs
```

**Step 2: `engine/evolution.py` 구현**

```python
"""
AI 전략 자가 진화 루프 오케스트레이터.

1회 진화 사이클:
  (1) 현재 전략 백테스팅
  (2) 종목 특성 분석
  (3) Claude AI에 개선된 전략 요청
  (4) 새 전략 코드 검증 및 저장
  (5) 새 전략 백테스팅
  (6) 성과 비교 -> 더 나은 전략 채택, 아니면 롤백

진화 이력은 logs/evolution_{code}.json에 JSON 형식으로 누적 저장한다.
"""
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional

import pandas as pd

from ai.claude_client import ClaudeClient
from ai.strategy_generator import save_strategy, get_latest_version, STRATEGIES_DIR
from engine.backtester import BacktestResult, run_backtest
from engine.strategy_loader import load_strategy
from utils.stock_analyzer import analyze_stock


# 진화 이력 저장 디렉토리
LOGS_DIR = Path("logs")


@dataclass
class GenerationResult:
    """
    단일 진화 세대의 결과 기록.

    Attributes:
        generation: 세대 번호 (1부터 시작)
        total_return: 해당 세대 전략의 총 수익률 (%)
        max_drawdown: 최대 낙폭 (%)
        trade_count: 거래 횟수
        win_rate: 승률 (%)
        adopted: 이전 세대보다 수익률이 높아 채택 여부
        error: 오류 발생 시 오류 메시지 (정상 시 None)
    """

    generation: int
    total_return: float
    max_drawdown: float
    trade_count: int
    win_rate: float
    adopted: bool
    error: Optional[str] = None


def _format_performance_text(result: Optional[BacktestResult], generation: int) -> str:
    """
    백테스팅 결과를 AI 프롬프트에 포함할 텍스트로 변환한다.

    Args:
        result: 백테스팅 결과 (None이면 초기 상태)
        generation: 현재 세대 번호

    Returns:
        성과 요약 텍스트
    """
    if result is None or generation == 1:
        return "이전 전략 없음 (첫 번째 세대). 기본 이동평균 교차 전략을 기준으로 개선해주세요."

    return (
        f"- 직전 세대({generation - 1}세대) 수익률: {result.total_return:.2f}%\n"
        f"- 최대 낙폭: {result.max_drawdown:.2f}%\n"
        f"- 거래 횟수: {result.trade_count}회\n"
        f"- 승률: {result.win_rate:.1f}%\n"
        f"수익률을 높이고 낙폭을 줄이는 방향으로 전략을 개선해주세요."
    )


def _save_history(code: str, history: List[GenerationResult]) -> None:
    """
    진화 이력을 logs/evolution_{code}.json에 저장한다.

    Args:
        code: 종목 코드 (6자리 숫자)
        history: 세대별 결과 리스트
    """
    LOGS_DIR.mkdir(exist_ok=True)
    log_path = LOGS_DIR / f"evolution_{code}.json"
    data = [asdict(r) for r in history]
    log_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _rollback_strategy(code: str, generation: int) -> bool:
    """
    현재 전략 파일을 직전 버전으로 롤백한다.

    strategies/history/strategy_{code}_v{generation-1}.py가 있으면
    strategies/strategy_{code}.py를 해당 파일로 교체한다.

    Args:
        code: 종목 코드
        generation: 롤백 대상 세대 번호 (롤백 후 이 세대의 파일은 삭제)

    Returns:
        True이면 롤백 성공, False이면 이력 파일 없어 롤백 불가
    """
    import shutil
    from ai.strategy_generator import HISTORY_DIR

    prev_version = generation - 1
    history_file = HISTORY_DIR / f"strategy_{code}_v{prev_version}.py"
    current_file = STRATEGIES_DIR / f"strategy_{code}.py"

    if history_file.exists():
        shutil.copy2(history_file, current_file)
        return True
    return False


def run_evolution(
    code: str,
    df: pd.DataFrame,
    start: str,
    end: str,
    generations: int = 3,
    initial_capital: float = 10_000_000,
) -> List[GenerationResult]:
    """
    지정된 종목에 대해 AI 전략 진화 루프를 실행한다.

    Args:
        code: 종목 코드 (6자리 숫자)
        df: 일봉 데이터 DataFrame (Open, High, Low, Close, Volume)
        start: 백테스팅 시작일 (YYYY-MM-DD)
        end: 백테스팅 종료일 (YYYY-MM-DD)
        generations: 진화 세대 수 (기본값: 3)
        initial_capital: 초기 투자 자본 (기본값: 1,000만원)

    Returns:
        List[GenerationResult]: 세대별 진화 결과 리스트

    Note:
        - Claude API 키가 없으면 EnvironmentError가 발생한다.
        - AI 생성 코드 오류 시 해당 세대는 건너뛰고 이전 전략을 유지한다.
    """
    print(f"\n[{code}] AI 전략 진화 시작 (총 {generations}세대)")
    print(f"  기간: {start} ~ {end}, 초기 자본: {initial_capital:,.0f}원")

    claude = ClaudeClient()
    history: List[GenerationResult] = []
    prev_result: Optional[BacktestResult] = None

    # 기준선: 현재 전략으로 초기 백테스팅
    print(f"\n  [기준] 현재 전략 백테스팅 중...")
    current_strategy_fn = load_strategy(code)
    try:
        baseline_result = run_backtest(df, current_strategy_fn, initial_capital)
        print(f"  기준 수익률: {baseline_result.total_return:.2f}%")
        prev_result = baseline_result
    except Exception as e:
        print(f"  [경고] 기준 백테스팅 실패: {e}. 수익률 0%로 초기화합니다.")
        prev_result = None

    # 진화 루프
    for gen in range(1, generations + 1):
        print(f"\n  [세대 {gen}/{generations}] 진화 중...")

        try:
            # 1. 종목 특성 분석
            analysis = analyze_stock(code, df)
            print(f"  변동성: {analysis.volatility_20d:.1f}%, 추세: {analysis.trend_direction}")

            # 2. AI에 개선된 전략 요청
            print(f"  Claude AI에 전략 생성 요청 중...")
            performance_text = _format_performance_text(prev_result, gen)
            new_code = claude.generate_strategy_code(
                code=code,
                start=start,
                end=end,
                analysis_summary=analysis.to_summary_text(),
                prev_performance=performance_text,
            )

            # 3. 전략 코드 저장 (문법 검증 포함)
            saved_path = save_strategy(code, new_code, generation=gen)
            print(f"  전략 저장: {saved_path}")

            # 4. 새 전략 로딩 및 백테스팅
            new_strategy_fn = load_strategy(code)
            new_result = run_backtest(df, new_strategy_fn, initial_capital)
            print(f"  새 전략 수익률: {new_result.total_return:.2f}%")

            # 5. 성과 비교 및 채택 여부 결정
            prev_return = prev_result.total_return if prev_result else 0.0
            adopted = new_result.total_return > prev_return

            if adopted:
                print(f"  채택: {prev_return:.2f}% -> {new_result.total_return:.2f}% (개선)")
                prev_result = new_result
            else:
                print(
                    f"  롤백: {new_result.total_return:.2f}% <= {prev_return:.2f}% "
                    f"(개선 없음, 이전 전략 유지)"
                )
                rollback_ok = _rollback_strategy(code, gen)
                if not rollback_ok:
                    print(f"  [경고] 롤백 파일 없음. 현재 파일 유지.")

            history.append(GenerationResult(
                generation=gen,
                total_return=new_result.total_return,
                max_drawdown=new_result.max_drawdown,
                trade_count=new_result.trade_count,
                win_rate=new_result.win_rate,
                adopted=adopted,
            ))

        except Exception as e:
            print(f"  [오류] 세대 {gen} 진화 실패: {e}")
            history.append(GenerationResult(
                generation=gen,
                total_return=prev_result.total_return if prev_result else 0.0,
                max_drawdown=prev_result.max_drawdown if prev_result else 0.0,
                trade_count=prev_result.trade_count if prev_result else 0,
                win_rate=prev_result.win_rate if prev_result else 0.0,
                adopted=False,
                error=str(e),
            ))

    # 진화 이력 저장
    _save_history(code, history)
    log_path = LOGS_DIR / f"evolution_{code}.json"
    print(f"\n  진화 이력 저장: {log_path}")

    return history


def print_evolution_summary(code: str, history: List[GenerationResult]) -> None:
    """
    진화 결과를 콘솔에 요약 출력한다.

    Args:
        code: 종목 코드
        history: 세대별 진화 결과 리스트
    """
    print(f"\n{'='*60}")
    print(f"[{code}] 진화 완료 요약")
    print(f"{'='*60}")
    print(f"{'세대':>4} | {'수익률':>8} | {'최대낙폭':>8} | {'거래':>4} | {'승률':>6} | 채택")
    print(f"{'-'*60}")

    for result in history:
        status = "O" if result.adopted else "X"
        error_mark = " [오류]" if result.error else ""
        print(
            f"{result.generation:>4} | "
            f"{result.total_return:>7.2f}% | "
            f"{result.max_drawdown:>7.2f}% | "
            f"{result.trade_count:>4}회 | "
            f"{result.win_rate:>5.1f}% | "
            f"{status}{error_mark}"
        )

    adopted_results = [r for r in history if r.adopted]
    if adopted_results:
        best = max(adopted_results, key=lambda r: r.total_return)
        print(f"\n최고 채택 세대: {best.generation}세대 (수익률: {best.total_return:.2f}%)")
    else:
        print("\n채택된 세대 없음 (초기 전략 유지)")
```

**Step 3: 즉시 실행 가능 여부 검증 (import 오류 확인)**

```bash
python -c "from engine.evolution import run_evolution; print('import 성공')"
```

Expected: `import 성공`

**Step 4: 커밋**

```bash
git add engine/evolution.py
git commit -m "feat: AI 전략 진화 루프 오케스트레이터 구현 (세대별 채택/롤백 포함)"
```

---

### Task 6: main.py 진화 모드 추가

**Files:**
- Modify: `main.py` (기존 파일에 --evolve, --generations 옵션 추가)

**Step 1: `main.py` 수정 — `--evolve`, `--generations` 옵션 추가**

기존 `parse_args()` 함수에 인자를 추가하고, `main()` 함수에 진화 모드 분기를 추가한다.

```python
"""
한국 주식 자가 진화형 퀀트 시스템 CLI 진입점.

사용법:
    # 기본 백테스팅 (Sprint 1)
    python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31

    # AI 전략 진화 모드 (Sprint 2)
    python main.py --codes 005930 --evolve --generations 3
    python main.py --codes 005930,000660 --evolve --generations 5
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
  python main.py --codes 005930 --evolve --generations 3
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
    parser.add_argument(
        "--evolve",
        action="store_true",
        help="AI 전략 진화 모드 활성화 (ANTHROPIC_API_KEY 필요)",
    )
    parser.add_argument(
        "--generations",
        type=int,
        default=3,
        help="진화 세대 수 (기본값: 3, --evolve 옵션과 함께 사용)",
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


def run_evolve_mode(code: str, start: str, end: str, generations: int) -> None:
    """
    단일 종목 AI 전략 진화 모드를 실행한다.

    Args:
        code: 종목 코드 (6자리 숫자)
        start: 시작일 (YYYY-MM-DD)
        end: 종료일 (YYYY-MM-DD)
        generations: 진화 세대 수
    """
    # 지연 임포트: --evolve 옵션 없을 때 anthropic 임포트 불필요
    from engine.evolution import run_evolution, print_evolution_summary

    print(f"\n  데이터 수집 중...")
    df = fetch_stock_data(code, start, end)
    print(f"  수집 완료: {len(df)}거래일")

    history = run_evolution(
        code=code,
        df=df,
        start=start,
        end=end,
        generations=generations,
    )

    print_evolution_summary(code, history)


def main() -> None:
    """메인 실행 함수."""
    args = parse_args()

    # 종목 코드 검증
    try:
        codes = parse_stock_codes(args.codes)
    except ValueError as e:
        print(f"오류: {e}", file=sys.stderr)
        sys.exit(1)

    if args.evolve:
        print(f"총 {len(codes)}개 종목 AI 전략 진화 시작 ({args.generations}세대)")
        for code in codes:
            try:
                run_evolve_mode(code, args.start, args.end, args.generations)
            except EnvironmentError as e:
                print(f"오류: {e}", file=sys.stderr)
                sys.exit(1)
            except Exception as e:
                print(f"  오류 [{code}]: {e}", file=sys.stderr)
                continue
    else:
        print(f"총 {len(codes)}개 종목 백테스팅 시작")
        for code in codes:
            try:
                run_single_backtest(code, args.start, args.end)
            except (ValueError, ConnectionError) as e:
                print(f"  오류 [{code}]: {e}", file=sys.stderr)
                continue

    print(f"\n완료")


if __name__ == "__main__":
    main()
```

**Step 2: `--help` 출력으로 옵션 확인**

```bash
python main.py --help
```

Expected: `--evolve`, `--generations` 옵션이 도움말에 표시됨

**Step 3: API 키 미설정 시 에러 메시지 확인**

```bash
# ANTHROPIC_API_KEY를 일시 해제하고 테스트
ANTHROPIC_API_KEY="" python main.py --codes 005930 --evolve --generations 1
```

Expected:
```
오류: ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.
설정 방법: export ANTHROPIC_API_KEY='your-api-key-here'
```

**Step 4: 기존 백테스팅 모드 하위 호환 확인**

```bash
python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31
```

Expected: Sprint 1과 동일한 백테스팅 결과 출력

**Step 5: 최종 커밋**

```bash
git add main.py
git commit -m "feat: main.py에 --evolve, --generations 옵션 추가 (AI 진화 모드)"
```

---

## 의존성 및 리스크

| 리스크 | 영향도 | 발생 가능성 | 대응 방안 |
|--------|--------|-------------|----------|
| AI 생성 코드 문법 오류 | 높음 | 높음 | compile() 사전 검증, 오류 시 폴백 처리 |
| Claude API 비용 초과 | 중간 | 중간 | 프롬프트 토큰 최소화, max_tokens 제한 |
| importlib 동적 로딩 실패 | 높음 | 중간 | 기본 전략으로 자동 폴백 |
| API 키 미설정 환경 | 높음 | 낮음 | EnvironmentError 명확한 안내 메시지 |
| AI 생성 전략의 위험 모듈 임포트 | 높음 | 낮음 | 허용 임포트 목록(pandas, numpy) 명시, compile() 격리 |
| 진화 루프 무한 반복 | 낮음 | 낮음 | generations 최대값으로 루프 제한 |

## 검증 방법

### CLI 검증 시나리오 (스프린트 완료 시 순차 실행)

```bash
# 시나리오 1: 3세대 진화 실행
python main.py --codes 005930 --evolve --generations 3
# 기대: 세대별 수익률 출력, strategy_005930.py 생성, evolution_005930.json 저장

# 시나리오 2: 전략 파일 생성 확인
ls strategies/strategy_005930.py
# 기대: 파일 존재

# 시나리오 3: 이력 파일 확인
ls strategies/history/
# 기대: strategy_005930_v1.py, strategy_005930_v2.py 등 이력 파일 존재

# 시나리오 4: 진화 이력 JSON 확인
cat logs/evolution_005930.json
# 기대: 세대별 수익률/채택 여부 기록

# 시나리오 5: API 키 미설정 에러
ANTHROPIC_API_KEY="" python main.py --codes 005930 --evolve
# 기대: "ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다" 메시지

# 시나리오 6: 기존 백테스팅 모드 하위 호환
python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31
# 기대: Sprint 1과 동일한 결과 출력
```

### 수동 확인 항목

- ⬜ 생성된 `strategy_005930.py`에 `generate_signals` 함수가 존재하는지 코드 확인
- ⬜ `logs/evolution_005930.json`의 `adopted` 필드가 올바르게 기록되는지 확인
- ⬜ 모든 함수에 한국어 docstring이 포함되었는지 코드 리뷰

## 예상 산출물

스프린트 완료 시 생성/수정되는 파일:

```
EvaluationStockTrader/
  main.py                          # --evolve, --generations 옵션 추가
  ai/
    __init__.py
    claude_client.py               # Claude API 래핑, 코드 블록 추출
    strategy_generator.py          # 전략 파일 저장, 버전 이력 관리
  utils/
    stock_analyzer.py              # 변동성/추세/거래량 분석
  engine/
    strategy_loader.py             # importlib 동적 임포트, 폴백
    evolution.py                   # 진화 루프 오케스트레이터
  strategies/
    strategy_005930.py             # AI 자동 생성 전략 (예시)
    history/
      strategy_005930_v1.py        # 세대별 이력 파일
      strategy_005930_v2.py
  logs/
    evolution_005930.json          # 세대별 진화 이력 JSON
```

## 품질 검증 체크리스트

- ✅ ROADMAP.md의 Sprint 3-4 작업 목록([F-02-1] ~ [F-02-6])이 모두 포함되었는가?
- ✅ writing-plans 스킬의 태스크 단위 구성(단계별 실행 가능 수준)을 준수하는가?
- ✅ 모든 태스크에 즉시 실행 가능한 검증 명령이 포함되었는가?
- ✅ 완료 기준(Definition of Done)이 측정 가능하고 명확한가?
- ✅ 파일이 `docs/sprint/sprint2.md` 경로에 저장되었는가?

---

## 검증 결과

- [배포 및 검증 체크리스트](sprint2/deploy.md)
- [코드 리뷰 보고서](sprint2/code-review-report.md)
