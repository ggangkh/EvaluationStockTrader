# Sprint 3 구현 계획: Streamlit 통합 대시보드

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Streamlit 기반 웹 대시보드(`app.py`)를 구축하여 종목 입력, 진화 실행, 수익률 차트, 코드 Diff 뷰, AI 로그를 하나의 인터페이스로 통합한다.

**Architecture:** `app.py`가 Streamlit 진입점으로, Sidebar(종목 입력 + 진화 실행)와 세 개의 탭(수익률 차트 / 코드 Diff / AI 로그)으로 구성된다. `st.session_state`가 앱 상태(진화 결과, 로그, 전략 이력)를 유지하며, "진화 시작" 버튼이 기존 `engine/evolution.py`의 `run_evolution()`을 직접 호출한다. Plotly로 누적 수익률 차트를, `difflib`로 전략 코드 Diff를 렌더링한다.

**Tech Stack:** Streamlit 1.35+, Plotly, difflib (표준 라이브러리), pandas, engine/evolution.py (기존 구현 재사용)

---

## 스프린트 개요

| 항목 | 내용 |
|------|------|
| 스프린트 번호 | Sprint 3 |
| 기간 | 2026-03-13 ~ 2026-03-26 (2주) |
| Phase | Phase 3 - Streamlit 통합 대시보드 |
| 목표 마일스톤 | M3 - Streamlit UI로 전체 기능 통합 |
| 팀 규모 | 1-2명 |
| 브랜치 | sprint3 |

## 스프린트 목표

`streamlit run app.py` 한 줄로 대시보드를 실행하고, Sidebar에서 종목 코드를 입력하여 "진화 시작"을 클릭하면 세대별 AI 전략 진화가 실행된다. 진화 완료 후 수익률 차트 탭에서 세대별 누적 수익률 곡선을, 코드 Diff 탭에서 전략 코드 변화를, AI 로그 탭에서 Claude의 추론 과정을 확인할 수 있다.

## 완료 기준 (Definition of Done)

- ⬜ `streamlit run app.py` 실행 후 `localhost:8501`에서 대시보드 접속 가능 (수동 검증 필요)
- ✅ Sidebar에 종목 코드 입력 필드, 세대 수 슬라이더, "진화 시작" 버튼 렌더링
- ⬜ 잘못된 종목 코드(예: `ABC`, `12345`) 입력 시 UI에서 에러 메시지 표시 (수동 검증 필요)
- ✅ "진화 시작" 클릭 시 `engine/evolution.py`의 `run_evolution()` 호출 및 진행 상태 표시 (코드 구현 완료)
- ✅ 수익률 차트 탭에서 세대별 누적 수익률 라인 차트 렌더링 (코드 구현 완료)
- ✅ 코드 Diff 탭에서 이전/현재 전략 코드 차이 HTML Diff 표시 (코드 구현 완료)
- ✅ AI 로그 탭에서 세대별 Claude 추론 과정 텍스트 표시 (코드 구현 완료)
- ✅ 모든 함수에 한국어 docstring 포함

## 검증 결과

- [배포 및 검증 체크리스트](sprint3/deploy.md)
- [코드 리뷰 보고서](sprint3/code-review-report.md)

## 구현 범위

### 포함 (In Scope)
- `app.py` - Streamlit 앱 진입점 (Sidebar + 3-Tab 레이아웃)
- `st.session_state` 기반 상태 관리 (진화 결과, AI 로그, 전략 버전 목록)
- Plotly 누적 수익률 라인 차트 (세대별 비교)
- `difflib.HtmlDiff` 기반 코드 Diff 뷰 (`st.components.v1.html` 렌더링)
- AI 로그 탭 (`st.expander` 세대별 접기/펼치기)
- `engine/evolution.py` 호출 통합 (기존 코드 수정 없이 wrapping)
- `requirements.txt`에 `plotly>=5.0` 추가

### 제외 (Out of Scope)
- 멀티 종목 병렬 처리 — Phase 4 Sprint 7에서 구현
- 사용자 인증 및 DB 영속화 — Backlog
- 실시간 스트리밍 업데이트 (`st.write_stream`) — 복잡도 과다
- Docker 환경 구성 — 기존 환경 그대로 사용

## 의존성 및 리스크

| 리스크 | 영향도 | 완화 전략 |
|--------|--------|-----------|
| Streamlit 재실행 모델로 상태 손실 | 높음 | 모든 진화 결과를 `st.session_state`에 저장, 중간 결과를 `logs/evolution_{code}.json`에 파일로도 저장 |
| 진화 루프 실행 시 UI 블로킹 | 중간 | `st.progress` + `st.status`로 진행 상태 시각화, 완료 후 탭 갱신 |
| `evolution.py`의 `print()` 출력이 Streamlit에 표시 안 됨 | 중간 | evolution.py를 직접 수정하지 않고, app.py에서 로그를 별도 캡처하는 wrapping 함수 구현 |
| plotly 미설치 | 낮음 | `requirements.txt`에 추가, 설치 안내 메시지 포함 |

---

## Task 1: 프로젝트 준비 - requirements.txt 업데이트 및 app.py 스켈레톤

**Files:**
- Modify: `requirements.txt`
- Create: `app.py`

### Step 1: plotly 의존성 추가

`requirements.txt`를 다음과 같이 수정한다:

```text
FinanceDataReader>=0.9
pandas>=2.0
anthropic>=0.25
streamlit>=1.35
plotly>=5.0
```

### Step 2: app.py 스켈레톤 생성

```python
"""
한국 주식 자가 진화형 퀀트 시스템 - Streamlit 대시보드.

실행 방법:
    streamlit run app.py

주요 구조:
    - Sidebar: 종목 코드 입력, 세대 수 슬라이더, 진화 시작 버튼
    - Tab 1 (수익률 차트): 세대별 누적 수익률 Plotly 라인 차트
    - Tab 2 (코드 Diff): 이전/현재 전략 코드 difflib HTML Diff
    - Tab 3 (AI 로그): Claude 추론 과정 세대별 expander
"""
import streamlit as st

# 페이지 설정 (반드시 첫 번째 Streamlit 호출)
st.set_page_config(
    page_title="AI 퀀트 트레이더",
    page_icon="📈",
    layout="wide",
)

# session_state 초기화
if "evolution_results" not in st.session_state:
    st.session_state.evolution_results = {}   # {code: List[GenerationResult]}
if "ai_logs" not in st.session_state:
    st.session_state.ai_logs = {}             # {code: List[dict]}
if "strategy_versions" not in st.session_state:
    st.session_state.strategy_versions = {}  # {code: List[str]} 전략 코드 버전 목록
if "last_code" not in st.session_state:
    st.session_state.last_code = ""

st.title("AI 퀀트 트레이더 — 자가 진화형 매매 전략")
st.caption("Phase 3: Streamlit 통합 대시보드")
```

### Step 3: Streamlit 앱 기동 확인

터미널에서 실행:
```bash
streamlit run app.py
```

예상 결과: `localhost:8501` 에서 타이틀 "AI 퀀트 트레이더 — 자가 진화형 매매 전략" 텍스트가 표시되는 빈 페이지 렌더링.

### Step 4: 커밋

```bash
git add requirements.txt app.py
git commit -m "feat: Streamlit 앱 스켈레톤 및 plotly 의존성 추가"
```

---

## Task 2: F-03-1 + F-03-2 — Sidebar 레이아웃 및 종목 입력 상태 관리

**Files:**
- Modify: `app.py`

**목표:** Sidebar에 종목 코드 입력, 세대 수 슬라이더, "진화 시작" 버튼을 배치하고 `st.session_state`로 상태를 관리한다.

### Step 1: Sidebar 렌더링 코드 작성

`app.py`의 `st.title()` 아래에 다음을 추가한다:

```python
# ── Sidebar: 종목 입력 및 설정 ──────────────────────────────────────────
with st.sidebar:
    st.header("설정")

    stock_input = st.text_input(
        "종목 코드",
        placeholder="예: 005930",
        help="6자리 숫자 종목 코드 (콤마로 복수 입력 가능: 005930, 000660)",
        value=st.session_state.last_code,
    )

    generations = st.slider(
        "진화 세대 수",
        min_value=1,
        max_value=10,
        value=3,
        step=1,
        help="클수록 더 많은 AI 전략 생성 시도 (Claude API 비용 증가)",
    )

    start_date = st.date_input(
        "백테스팅 시작일",
        value=pd.Timestamp("2024-01-01"),
        format="YYYY-MM-DD",
    )

    end_date = st.date_input(
        "백테스팅 종료일",
        value=pd.Timestamp("2024-12-31"),
        format="YYYY-MM-DD",
    )

    run_button = st.button(
        "진화 시작",
        type="primary",
        use_container_width=True,
    )

    st.divider()
    st.subheader("진화 상태")

    if st.session_state.evolution_results:
        for c, results in st.session_state.evolution_results.items():
            adopted = sum(1 for r in results if r.adopted)
            best_return = max((r.total_return for r in results), default=0.0)
            st.success(f"**{c}** — {len(results)}세대 완료 ({adopted}세대 채택, 최고 {best_return:.1f}%)")
    else:
        st.info("아직 진화 실행 결과 없음")
```

**주의:** `import pandas as pd`를 파일 상단 임포트 블록에 추가해야 한다.

### Step 2: 종목 코드 검증 함수 추가

`app.py` 상단 임포트 블록 아래에 헬퍼 함수를 추가한다:

```python
from utils.stock_code import parse_stock_codes


def validate_and_parse_codes(raw_input: str) -> tuple[list[str], str]:
    """
    사용자 입력 종목 코드 문자열을 검증하고 파싱한다.

    Args:
        raw_input: 사용자가 입력한 문자열 (예: "005930, 000660")

    Returns:
        (유효한 종목 코드 리스트, 에러 메시지) 튜플.
        에러 없으면 에러 메시지는 빈 문자열.
    """
    if not raw_input.strip():
        return [], "종목 코드를 입력해주세요."
    try:
        codes = parse_stock_codes(raw_input)
        return codes, ""
    except ValueError as e:
        return [], str(e)
```

### Step 3: 검증 결과 실시간 피드백

Sidebar의 `run_button` 직전에 실시간 유효성 표시를 추가한다:

```python
    # 실시간 종목 코드 검증 피드백
    if stock_input:
        codes_preview, err = validate_and_parse_codes(stock_input)
        if err:
            st.error(f"오류: {err}")
        else:
            st.success(f"유효한 종목 {len(codes_preview)}개: {', '.join(codes_preview)}")
```

### Step 4: 수동으로 UI 확인

브라우저에서 다음 동작을 확인한다:
- 종목 코드 `ABC` 입력 → 빨간 에러 메시지 표시
- 종목 코드 `12345` 입력 → 빨간 에러 메시지 표시 (5자리)
- 종목 코드 `005930` 입력 → 초록 "유효한 종목 1개" 표시

### Step 5: 커밋

```bash
git add app.py
git commit -m "feat: Sidebar 종목 입력 UI 및 실시간 코드 검증 추가"
```

---

## Task 3: F-03-6 — 진화 실행 통합 (evolution.py 호출 + 로그 캡처)

**Files:**
- Modify: `app.py`

**목표:** "진화 시작" 버튼 클릭 시 `run_evolution()`을 호출하고, 진행 상태를 `st.progress`로 표시하며, AI 로그를 `session_state`에 저장한다.

### Step 1: evolution.py wrapping 함수 구현

`validate_and_parse_codes` 함수 아래에 추가한다:

```python
import io
import contextlib
from pathlib import Path
from engine.evolution import run_evolution, GenerationResult
from utils.data_fetcher import fetch_stock_data


def run_evolution_with_log(
    code: str,
    start: str,
    end: str,
    generations: int,
) -> tuple[list[GenerationResult], list[str], list[str]]:
    """
    진화 루프를 실행하고 세대별 결과와 콘솔 로그, 전략 코드 버전을 반환한다.

    Args:
        code: 종목 코드 (6자리 숫자)
        start: 백테스팅 시작일 (YYYY-MM-DD)
        end: 백테스팅 종료일 (YYYY-MM-DD)
        generations: 진화 세대 수

    Returns:
        (GenerationResult 리스트, 콘솔 로그 텍스트 리스트, 전략 코드 버전 리스트) 튜플.
        전략 코드 버전 리스트: [v0(기본), v1, v2, ...] 순서로 각 세대 전략 코드 문자열.
    """
    log_lines: list[str] = []
    strategy_versions: list[str] = []

    # 기본 전략 코드(v0) 캡처
    base_strategy_path = Path(f"strategies/strategy_{code}.py")
    if base_strategy_path.exists():
        strategy_versions.append(base_strategy_path.read_text(encoding="utf-8"))
    else:
        default_path = Path("strategies/strategy_default.py")
        strategy_versions.append(default_path.read_text(encoding="utf-8"))

    # 콘솔 출력 캡처하며 진화 실행
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        df = fetch_stock_data(code, start, end)
        history = run_evolution(
            code=code,
            df=df,
            start=start,
            end=end,
            generations=generations,
        )

    log_text = buffer.getvalue()
    log_lines = [line for line in log_text.splitlines() if line.strip()]

    # 세대별 전략 코드 버전 캡처
    history_dir = Path("strategies/history")
    for gen in range(1, generations + 1):
        version_path = history_dir / f"strategy_{code}_v{gen}.py"
        if version_path.exists():
            strategy_versions.append(version_path.read_text(encoding="utf-8"))
        elif base_strategy_path.exists():
            strategy_versions.append(base_strategy_path.read_text(encoding="utf-8"))

    return history, log_lines, strategy_versions
```

### Step 2: "진화 시작" 버튼 핸들러 구현

Sidebar 섹션 아래(탭 섹션 앞)에 추가한다:

```python
# ── 진화 실행 핸들러 ─────────────────────────────────────────────────────
if run_button:
    codes, err = validate_and_parse_codes(stock_input)
    if err:
        st.error(f"종목 코드 오류: {err}")
    else:
        st.session_state.last_code = stock_input
        start_str = start_date.strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")

        progress_bar = st.progress(0, text="진화 준비 중...")

        for idx, code in enumerate(codes):
            progress_pct = int(idx / len(codes) * 100)
            progress_bar.progress(progress_pct, text=f"[{code}] 데이터 수집 및 진화 실행 중...")

            try:
                with st.status(f"[{code}] AI 전략 진화 실행 중...", expanded=True) as status:
                    st.write(f"종목: {code} | 기간: {start_str} ~ {end_str} | 세대: {generations}")
                    history, log_lines, versions = run_evolution_with_log(
                        code=code,
                        start=start_str,
                        end=end_str,
                        generations=generations,
                    )
                    st.session_state.evolution_results[code] = history
                    st.session_state.ai_logs[code] = log_lines
                    st.session_state.strategy_versions[code] = versions
                    status.update(label=f"[{code}] 진화 완료!", state="complete")

            except EnvironmentError:
                st.error(
                    "ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다. "
                    "`export ANTHROPIC_API_KEY='your-key'`를 실행한 후 다시 시도해주세요."
                )
            except Exception as e:
                st.error(f"[{code}] 진화 실행 오류: {e}")

        progress_bar.progress(100, text="모든 종목 진화 완료!")
        st.rerun()
```

### Step 3: 동작 확인 체크리스트

수동으로 다음을 확인한다:
- 잘못된 종목 코드 입력 후 "진화 시작" → 에러 메시지만 표시, 진화 실행 안 됨
- 유효한 종목 코드 `005930` + 세대 수 1 + API 키 미설정 → `ANTHROPIC_API_KEY` 안내 에러 표시
- Sidebar "진화 상태" 섹션에 완료된 종목 정보 표시 확인

### Step 4: 커밋

```bash
git add app.py
git commit -m "feat: 진화 루프 실행 통합 및 콘솔 로그 캡처 구현"
```

---

## Task 4: F-03-3 — 수익률 차트 탭 (Plotly 누적 수익률)

**Files:**
- Modify: `app.py`

**목표:** 세대별 백테스팅 결과를 Plotly 라인 차트로 시각화한다. 각 세대의 `total_return`을 바 차트로, 백테스팅 포트폴리오 가치 시계열을 라인 차트로 표시한다.

### Step 1: 탭 레이아웃 생성

진화 실행 핸들러 아래에 탭 레이아웃을 추가한다:

```python
import plotly.graph_objects as go

# ── 탭 레이아웃 ──────────────────────────────────────────────────────────
tab_chart, tab_diff, tab_log = st.tabs(["수익률 차트", "코드 Diff", "AI 로그"])
```

### Step 2: 수익률 차트 탭 구현

```python
with tab_chart:
    st.subheader("세대별 수익률 비교")

    if not st.session_state.evolution_results:
        st.info("Sidebar에서 종목 코드를 입력하고 '진화 시작'을 클릭하세요.")
    else:
        # 종목 선택 (복수 종목 지원 준비)
        available_codes = list(st.session_state.evolution_results.keys())
        selected_code = st.selectbox(
            "종목 선택",
            available_codes,
            key="chart_code_select",
        )

        results = st.session_state.evolution_results[selected_code]

        # 세대별 수익률 바 차트
        generations_nums = [f"{r.generation}세대" for r in results]
        returns = [r.total_return for r in results]
        colors = ["#2ecc71" if r.adopted else "#e74c3c" for r in results]

        fig_bar = go.Figure()
        fig_bar.add_trace(go.Bar(
            x=generations_nums,
            y=returns,
            marker_color=colors,
            text=[f"{v:.2f}%" for v in returns],
            textposition="outside",
            name="세대별 수익률",
        ))
        fig_bar.update_layout(
            title=f"[{selected_code}] 세대별 총 수익률 (초록=채택, 빨강=롤백)",
            xaxis_title="세대",
            yaxis_title="수익률 (%)",
            height=350,
            showlegend=False,
        )
        st.plotly_chart(fig_bar, use_container_width=True)

        # 세대별 지표 요약 테이블
        st.subheader("세대별 상세 지표")
        table_data = {
            "세대": [r.generation for r in results],
            "수익률 (%)": [f"{r.total_return:.2f}" for r in results],
            "최대낙폭 (%)": [f"{r.max_drawdown:.2f}" for r in results],
            "거래 횟수": [r.trade_count for r in results],
            "승률 (%)": [f"{r.win_rate:.1f}" for r in results],
            "채택": ["채택" if r.adopted else "롤백" for r in results],
        }
        import pandas as pd
        st.dataframe(
            pd.DataFrame(table_data),
            use_container_width=True,
            hide_index=True,
        )
```

### Step 3: 차트 렌더링 확인

진화 실행 후 수익률 차트 탭에서 다음을 확인한다:
- 세대 수만큼 바 차트 막대 표시
- 채택된 세대는 초록색, 롤백된 세대는 빨간색
- 하단 테이블에 수익률, 최대낙폭, 거래 횟수, 승률 표시

### Step 4: 커밋

```bash
git add app.py
git commit -m "feat: 세대별 수익률 Plotly 바 차트 및 지표 테이블 구현"
```

---

## Task 5: F-03-4 — 코드 Diff 탭 (difflib HTML Diff)

**Files:**
- Modify: `app.py`

**목표:** `difflib.HtmlDiff`를 사용하여 이전 세대와 현재 세대의 전략 코드 차이를 HTML로 렌더링한다.

### Step 1: 코드 Diff 탭 구현

```python
with tab_diff:
    st.subheader("전략 코드 변화 (Diff 뷰)")

    if not st.session_state.strategy_versions:
        st.info("진화를 먼저 실행해야 코드 Diff를 볼 수 있습니다.")
    else:
        available_codes_diff = list(st.session_state.strategy_versions.keys())
        selected_code_diff = st.selectbox(
            "종목 선택",
            available_codes_diff,
            key="diff_code_select",
        )

        versions = st.session_state.strategy_versions[selected_code_diff]

        if len(versions) < 2:
            st.warning("비교할 버전이 2개 이상 필요합니다.")
        else:
            # 버전 선택 드롭다운
            version_labels = [f"v{i} ({'기본' if i == 0 else f'{i}세대'})" for i in range(len(versions))]
            col1, col2 = st.columns(2)
            with col1:
                from_ver = st.selectbox("이전 버전", range(len(versions)), format_func=lambda i: version_labels[i], key="diff_from")
            with col2:
                to_ver = st.selectbox("현재 버전", range(len(versions)), index=len(versions) - 1, format_func=lambda i: version_labels[i], key="diff_to")

            if from_ver == to_ver:
                st.info("서로 다른 버전을 선택해주세요.")
            else:
                import difflib
                differ = difflib.HtmlDiff(wrapcolumn=80)
                from_lines = versions[from_ver].splitlines(keepends=True)
                to_lines = versions[to_ver].splitlines(keepends=True)
                html_diff = differ.make_file(
                    from_lines,
                    to_lines,
                    fromdesc=version_labels[from_ver],
                    todesc=version_labels[to_ver],
                    context=True,
                    numlines=3,
                )

                # CSS 스타일 추가 (가독성 향상)
                html_with_style = f"""
                <style>
                    .diff_header {{ background-color: #f0f0f0; }}
                    td.diff_add {{ background-color: #d4edda; }}
                    td.diff_chg {{ background-color: #fff3cd; }}
                    td.diff_sub {{ background-color: #f8d7da; }}
                    table.diff {{ font-family: monospace; font-size: 12px; width: 100%; }}
                </style>
                {html_diff}
                """

                st.components.v1.html(html_with_style, height=600, scrolling=True)

                # 변경 통계
                added = sum(1 for l in to_lines if l.strip())
                st.caption(f"비교: {version_labels[from_ver]} → {version_labels[to_ver]} | 총 {len(to_lines)}줄")
```

### Step 2: Diff 렌더링 확인

진화 실행 후 코드 Diff 탭에서 다음을 확인한다:
- 버전 선택 드롭다운에서 v0(기본)과 v1(1세대) 선택
- 추가된 줄은 초록색, 삭제된 줄은 빨간색, 변경된 줄은 노란색으로 표시
- 스크롤 가능한 HTML 렌더링

### Step 3: 커밋

```bash
git add app.py
git commit -m "feat: difflib HTML Diff 기반 전략 코드 변화 비교 탭 구현"
```

---

## Task 6: F-03-5 — AI 로그 탭 (Claude 추론 과정 표시)

**Files:**
- Modify: `app.py`

**목표:** 진화 실행 중 캡처된 콘솔 로그를 세대별 `st.expander`로 표시하고, 세대별 결과 요약을 함께 제공한다.

### Step 1: AI 로그 탭 구현

```python
with tab_log:
    st.subheader("AI 진화 실행 로그")

    if not st.session_state.ai_logs:
        st.info("진화를 먼저 실행해야 로그를 볼 수 있습니다.")
    else:
        available_codes_log = list(st.session_state.ai_logs.keys())
        selected_code_log = st.selectbox(
            "종목 선택",
            available_codes_log,
            key="log_code_select",
        )

        log_lines = st.session_state.ai_logs[selected_code_log]
        results = st.session_state.evolution_results.get(selected_code_log, [])

        if not log_lines:
            st.warning("저장된 로그가 없습니다.")
        else:
            # 전체 로그 (접을 수 있는 expander)
            with st.expander("전체 실행 로그 보기", expanded=False):
                st.code("\n".join(log_lines), language=None)

            st.divider()

            # 세대별 결과 요약 카드
            st.subheader("세대별 진화 결과 요약")
            if results:
                cols = st.columns(min(len(results), 4))
                for i, result in enumerate(results):
                    col = cols[i % len(cols)]
                    with col:
                        status_icon = "채택" if result.adopted else "롤백"
                        delta_color = "normal" if result.adopted else "inverse"
                        with st.container(border=True):
                            st.metric(
                                label=f"{result.generation}세대 [{status_icon}]",
                                value=f"{result.total_return:.2f}%",
                                delta=f"승률 {result.win_rate:.1f}%",
                                delta_color=delta_color,
                            )
                            st.caption(f"낙폭: {result.max_drawdown:.2f}% | 거래: {result.trade_count}회")

            # logs/evolution_{code}.json 파일 링크
            import json
            from pathlib import Path
            log_file = Path(f"logs/evolution_{selected_code_log}.json")
            if log_file.exists():
                st.divider()
                with st.expander(f"진화 이력 JSON ({log_file.name})", expanded=False):
                    try:
                        log_data = json.loads(log_file.read_text(encoding="utf-8"))
                        st.json(log_data)
                    except Exception:
                        st.code(log_file.read_text(encoding="utf-8"))
```

### Step 2: 로그 탭 확인

진화 실행 후 AI 로그 탭에서 다음을 확인한다:
- "전체 실행 로그 보기" expander 클릭 시 콘솔 출력 텍스트 표시
- 세대별 결과 카드에 수익률, 승률, 최대낙폭 표시
- 채택된 세대는 양수 delta(초록), 롤백된 세대는 inverse(빨강) 표시
- `logs/evolution_{code}.json` 내용이 JSON 형식으로 표시

### Step 3: 커밋

```bash
git add app.py
git commit -m "feat: AI 진화 로그 탭 및 세대별 결과 요약 카드 구현"
```

---

## Task 7: 전체 통합 검증 및 엣지 케이스 처리

**Files:**
- Modify: `app.py`

**목표:** 전체 앱이 정상 동작하는지 확인하고, 엣지 케이스(빈 데이터, API 키 없음, 잘못된 종목 코드)를 처리한다.

### Step 1: 임포트 정리

`app.py` 상단의 모든 임포트를 파일 최상단으로 모은다 (중복 제거):

```python
"""
한국 주식 자가 진화형 퀀트 시스템 - Streamlit 대시보드.
...
"""
import contextlib
import difflib
import io
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1

from engine.evolution import run_evolution, GenerationResult
from utils.data_fetcher import fetch_stock_data
from utils.stock_code import parse_stock_codes
```

### Step 2: 엣지 케이스 확인 체크리스트

브라우저에서 수동으로 확인한다:

**에러 케이스:**
- 종목 코드 빈 문자열 입력 후 "진화 시작" → "종목 코드를 입력해주세요" 에러
- 종목 코드 `ABCDEF` 입력 후 "진화 시작" → "종목 코드는 6자리 숫자" 에러
- API 키 미설정 상태에서 유효한 종목 코드로 "진화 시작" → `ANTHROPIC_API_KEY` 안내 에러

**정상 케이스:**
- 유효한 종목 코드 입력 후 "진화 시작" → `st.status`에서 진행 상태 표시
- 진화 완료 후 Sidebar "진화 상태"에 결과 요약 표시
- 탭 간 전환 시 데이터 유지 (session_state 동작 확인)
- 수익률 차트 탭 → 세대별 바 차트 렌더링
- 코드 Diff 탭 → v0 vs v1 Diff HTML 렌더링
- AI 로그 탭 → 세대별 결과 카드 및 JSON 로그 표시

### Step 3: 최종 커밋

```bash
git add app.py
git commit -m "feat: Sprint 3 Streamlit 대시보드 전체 통합 완료"
```

---

## Playwright MCP 검증 시나리오

> `streamlit run app.py` 실행 후 아래 순서로 검증한다.

**Sidebar 종목 입력 검증:**
1. `browser_navigate` → `http://localhost:8501` 접속
2. `browser_snapshot` → Sidebar에 종목 코드 입력 필드, "진화 시작" 버튼, 세대 수 슬라이더 존재 확인
3. `browser_type` → 종목 코드 입력 필드에 `005930` 입력
4. `browser_snapshot` → 초록색 "유효한 종목 1개" 피드백 확인

**잘못된 종목 코드 검증:**
1. `browser_type` → 종목 코드 입력 필드에 `ABC` 입력
2. `browser_snapshot` → 빨간 에러 메시지 표시 확인
3. `browser_click` → "진화 시작" 버튼 클릭
4. `browser_snapshot` → 에러 메시지만 표시, 진화 실행 안 됨 확인

**탭 구조 검증:**
1. `browser_snapshot` → "수익률 차트", "코드 Diff", "AI 로그" 탭 3개 존재 확인
2. `browser_click` → 각 탭 클릭 후 "진화를 먼저 실행해야" 안내 메시지 표시 확인

**공통 검증:**
- `browser_console_messages(level: "error")` → 콘솔 에러 없음 확인

---

## 예상 산출물

| 파일 | 설명 |
|------|------|
| `app.py` | Streamlit 대시보드 진입점 (신규 생성, ~200줄) |
| `requirements.txt` | `plotly>=5.0` 추가 |

## 기술 고려사항

- **Streamlit 재실행 모델**: 버튼 클릭 시 전체 스크립트가 재실행되므로, 진화 결과는 반드시 `st.session_state`에 저장해야 한다.
- **evolution.py 무수정 원칙**: `run_evolution()`을 직접 수정하지 않고 app.py에서 wrapping한다. Karpathy 원칙 — 기존 동작 코드를 건드리지 않는다.
- **콘솔 출력 캡처**: `contextlib.redirect_stdout`으로 `evolution.py`의 `print()` 출력을 캡처한다. Claude API 실제 프롬프트/응답은 `claude_client.py`를 수정하지 않으므로 캡처되지 않으며, 이는 Out of Scope이다.
- **plotly 선택 이유**: Streamlit 내장 `st.line_chart`보다 세대별 색상 구분, 텍스트 레이블 등 커스터마이징이 필요하므로 Plotly를 사용한다.
- **difflib 선택 이유**: 외부 라이브러리 없이 표준 라이브러리로 HTML Diff를 생성할 수 있어 Karpathy 단순함 원칙에 부합한다.
