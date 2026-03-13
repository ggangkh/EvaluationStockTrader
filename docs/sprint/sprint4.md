# Sprint 4 구현 계획

## 검증 결과

- [배포 및 검증 체크리스트](sprint4/deploy.md)

---

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 멀티 종목 병렬 처리, 종목별 탭 분리 대시보드, 성과 비교 테이블, 에러 핸들링 강화, 데모 모드, README 작성을 통해 시스템 완성판(M4)을 달성한다.

**Architecture:** 단일 종목 파이프라인을 `engine/multi_runner.py`로 확장하여 concurrent.futures 기반 병렬 처리를 지원한다. `app.py`는 진화 결과를 종목 수만큼 동적 탭으로 표시하고, 메인 영역 상단에 성과 비교 테이블을 추가한다. 데모 모드는 `ANTHROPIC_API_KEY` 미설정 시 자동 감지되어 미리 저장된 샘플 데이터로 대시보드를 제공한다.

**Tech Stack:** Python 3.11+, concurrent.futures (ThreadPoolExecutor), Streamlit, Plotly, FinanceDataReader, Anthropic SDK, difflib, pathlib

---

## 스프린트 개요

| 항목 | 내용 |
|------|------|
| 스프린트 번호 | Sprint 4 (ROADMAP Phase 4 — Sprint 7-8) |
| 기간 | 2026-03-13 ~ 2026-03-26 (2주) |
| Phase | Phase 4 - 멀티 종목 병렬 처리 및 최적화 |
| 목표 마일스톤 | M4 - 멀티 종목 + 데모 모드 (정식 릴리스) |
| 팀 규모 | 1-2명 소규모 팀 |
| 브랜치 | sprint4 |

## 스프린트 목표

`python main.py --codes 005930,000660,035420 --evolve --generations 3` 한 줄로 3개 종목이 순차 진화 완료되고, 한 종목이 실패해도 나머지에 영향이 없다. 대시보드에서는 종목 수만큼 동적 탭이 생성되어 각 종목의 수익률 차트/코드 Diff/AI 로그를 독립적으로 확인할 수 있다. 메인 영역 상단의 성과 비교 테이블은 전 종목 결과를 수익률 내림차순으로 요약한다. `ANTHROPIC_API_KEY` 미설정 시 데모 모드가 자동으로 활성화되어 API 키 없이도 대시보드를 체험할 수 있으며, `README.md`로 프로젝트 전체 가이드가 완성된다.

## 완료 기준 (Definition of Done)

- ✅ `python main.py --codes 005930,000660 --evolve --generations X` — 2개 종목 순차 백테스팅 완료 확인 (한 종목 실패 시 나머지 영향 없음)
- ⬜ Streamlit 대시보드에서 종목별 탭을 클릭하여 각 종목 결과 확인 가능 (수동 검증 필요)
- ⬜ 성과 비교 테이블에 전 종목 결과 요약이 수익률 내림차순으로 표시 (수동 검증 필요)
- ✅ `python main.py --demo` 실행 시 API 키 없이 샘플 결과 출력 — CLI 데모 모드 구현 완료
- ⬜ 대시보드 실행 시 API 키 미설정이면 데모 모드 배너 표시 및 샘플 데이터 로드 가능 (수동 검증 필요)
- ✅ `README.md`에 설치/실행 방법이 문서화됨
- ✅ `engine/multi_runner.py` 생성 완료 (순차/병렬 모드, 종목 수 상한 10개)
- ✅ `demo/demo_data.py` 생성 완료 (샘플 데이터, 진화 이력, 전략 버전)
- ✅ 네트워크 오류 시 재시도 로직 (최대 3회, 지수 백오프) — 기존 data_fetcher.py에 구현됨
- ✅ 모든 신규 코드에 한국어 docstring 포함 (multi_runner.py, demo_data.py)

## 구현 범위

### 포함 항목
- **[F-01-7]** `engine/multi_runner.py` — 멀티 종목 순차/병렬 백테스팅 오케스트레이터
- **[F-03-7]** `app.py` 업데이트 — 종목별 동적 탭 생성
- **[F-03-8]** 전 종목 성과 비교 테이블 (메인 페이지)
- **[공통]** 에러 핸들링 강화 (네트워크 재시도, 폴백 안전화)
- **[공통]** 데모 모드 (`--demo` CLI 옵션, API 키 자동 감지)
- **[공통]** 코드 정리 및 `README.md` 작성

### 제외 항목 (Backlog)
- 실시간 매매 연동
- 포트폴리오 수준 수익률 합산
- 알림 시스템 (텔레그램/슬랙)
- 데이터베이스 도입

---

## 의존성 및 리스크

| 항목 | 내용 | 대응 방안 |
|------|------|-----------|
| ThreadPoolExecutor + FinanceDataReader | rate limit 가능성 | max_workers=3 상한, 요청 간격 조절 |
| Streamlit 동적 탭 | session_state 복잡도 증가 | 종목 수 상한 10개 적용 |
| 데모 모드 샘플 데이터 | 실제 데이터 미수신 시 혼란 | 배너로 "데모 모드" 명시 |
| AI 생성 코드 런타임 오류 | 병렬 실행 시 한 종목 실패 전파 | 종목별 독립 try/except 처리 |

---

## Task 1: engine/multi_runner.py 구현

**목표:** 복수 종목을 순차 또는 병렬로 진화 실행하고, 종목별 결과를 딕셔너리로 반환한다.

**파일:**
- 생성: `engine/multi_runner.py`

**배경 이해:**
- `engine/evolution.py`의 `run_evolution(code, df, start, end, generations)` 함수가 단일 종목 진화를 담당한다.
- `utils/data_fetcher.py`의 `fetch_stock_data(code, start, end)` 로 데이터를 가져온다.
- 병렬 모드는 `concurrent.futures.ThreadPoolExecutor`를 사용한다.

**Step 1: 파일 생성 및 기본 구조 작성**

```python
# engine/multi_runner.py
"""
멀티 종목 순차/병렬 진화 실행 오케스트레이터.

단일 종목 진화(engine/evolution.py)를 복수 종목에 확장하여
순차 모드(--parallel 미사용)와 병렬 모드(--parallel 사용)를 지원한다.

병렬 모드: concurrent.futures.ThreadPoolExecutor
- max_workers=3: FinanceDataReader rate limit 방지
- 한 종목 실패 시 나머지 종목에 영향 없음
"""
from __future__ import annotations

import concurrent.futures
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from engine.evolution import GenerationResult, run_evolution
from utils.data_fetcher import fetch_stock_data


# ThreadPoolExecutor 최대 워커 수 (rate limit 방지)
MAX_PARALLEL_WORKERS = 3


@dataclass
class StockRunResult:
    """
    단일 종목 멀티런 실행 결과.

    Attributes:
        code: 종목 코드 (6자리 숫자)
        history: 세대별 진화 결과 리스트
        error: 실행 오류 메시지 (성공 시 None)
        status: "completed" | "failed"
    """
    code: str
    history: List[GenerationResult] = field(default_factory=list)
    error: Optional[str] = None
    status: str = "failed"
```

**Step 2: 단일 종목 실행 헬퍼 함수 작성**

```python
def _run_single(
    code: str,
    start: str,
    end: str,
    generations: int,
    initial_capital: float,
) -> StockRunResult:
    """
    단일 종목 진화를 실행하고 StockRunResult를 반환한다.

    ThreadPoolExecutor 내부에서 호출되므로 예외를 StockRunResult로 감싼다.

    Args:
        code: 종목 코드 (6자리 숫자)
        start: 백테스팅 시작일 (YYYY-MM-DD)
        end: 백테스팅 종료일 (YYYY-MM-DD)
        generations: 진화 세대 수
        initial_capital: 초기 투자 자본 (원)

    Returns:
        StockRunResult: 성공 시 history 포함, 실패 시 error 메시지 포함
    """
    try:
        print(f"  [{code}] 데이터 수집 시작...")
        df = fetch_stock_data(code, start, end)
        print(f"  [{code}] {len(df)}거래일 수집 완료")

        history = run_evolution(
            code=code,
            df=df,
            start=start,
            end=end,
            generations=generations,
            initial_capital=initial_capital,
        )
        return StockRunResult(code=code, history=history, status="completed")

    except EnvironmentError as e:
        # API 키 미설정 오류는 상위로 전파 (데모 모드 감지용)
        raise
    except Exception as e:
        error_msg = f"[{code}] 진화 실패: {e}"
        print(f"  오류: {error_msg}")
        return StockRunResult(code=code, error=error_msg, status="failed")
```

**Step 3: 순차 실행 함수 작성**

```python
def run_sequential(
    codes: List[str],
    start: str,
    end: str,
    generations: int = 3,
    initial_capital: float = 10_000_000,
) -> Dict[str, StockRunResult]:
    """
    복수 종목을 순차적으로 진화 실행한다.

    Args:
        codes: 종목 코드 리스트
        start: 백테스팅 시작일 (YYYY-MM-DD)
        end: 백테스팅 종료일 (YYYY-MM-DD)
        generations: 진화 세대 수
        initial_capital: 초기 투자 자본 (원)

    Returns:
        {종목코드: StockRunResult} 딕셔너리
    """
    results: Dict[str, StockRunResult] = {}
    total = len(codes)

    for i, code in enumerate(codes, 1):
        print(f"\n[{i}/{total}] {code} 진화 시작...")
        result = _run_single(code, start, end, generations, initial_capital)
        results[code] = result
        status_text = "완료" if result.status == "completed" else f"실패: {result.error}"
        print(f"  [{code}] {status_text}")

    return results
```

**Step 4: 병렬 실행 함수 작성**

```python
def run_parallel(
    codes: List[str],
    start: str,
    end: str,
    generations: int = 3,
    initial_capital: float = 10_000_000,
    max_workers: int = MAX_PARALLEL_WORKERS,
) -> Dict[str, StockRunResult]:
    """
    복수 종목을 ThreadPoolExecutor로 병렬 진화 실행한다.

    max_workers=3으로 FinanceDataReader rate limit을 방지한다.
    한 종목이 실패해도 나머지 종목 실행에 영향을 주지 않는다.

    Args:
        codes: 종목 코드 리스트 (최대 10개 권장)
        start: 백테스팅 시작일 (YYYY-MM-DD)
        end: 백테스팅 종료일 (YYYY-MM-DD)
        generations: 진화 세대 수
        initial_capital: 초기 투자 자본 (원)
        max_workers: 병렬 워커 수 (기본값: 3)

    Returns:
        {종목코드: StockRunResult} 딕셔너리
    """
    results: Dict[str, StockRunResult] = {}

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Future -> code 매핑
        future_to_code = {
            executor.submit(
                _run_single, code, start, end, generations, initial_capital
            ): code
            for code in codes
        }

        for future in concurrent.futures.as_completed(future_to_code):
            code = future_to_code[future]
            try:
                result = future.result()
                results[code] = result
            except EnvironmentError as e:
                # API 키 오류: 모든 pending future 취소 후 재발생
                for f in future_to_code:
                    f.cancel()
                raise
            except Exception as e:
                results[code] = StockRunResult(
                    code=code,
                    error=str(e),
                    status="failed",
                )

    return results
```

**Step 5: 결과 요약 출력 함수 작성**

```python
def print_multi_summary(results: Dict[str, StockRunResult]) -> None:
    """
    멀티 종목 실행 결과를 콘솔에 요약 출력한다.

    Args:
        results: run_sequential 또는 run_parallel 반환값
    """
    print(f"\n{'='*60}")
    print(f"멀티 종목 실행 요약 ({len(results)}개 종목)")
    print(f"{'='*60}")
    print(f"{'종목':>8} | {'상태':>8} | {'최고수익률':>10} | {'채택세대':>8}")
    print(f"{'-'*60}")

    for code, result in sorted(results.items()):
        if result.status == "completed" and result.history:
            best_return = max(
                (r.total_return for r in result.history if r.adopted),
                default=0.0,
            )
            adopted_count = sum(1 for r in result.history if r.adopted)
            print(f"{code:>8} | {'완료':>8} | {best_return:>9.2f}% | {adopted_count:>8}세대")
        else:
            print(f"{code:>8} | {'실패':>8} | {'N/A':>10} | {'N/A':>8}")
```

**Step 6: 동작 검증 (파일 하단 `__main__` 블록)**

```python
if __name__ == "__main__":
    # 로컬 실행 검증: 실제 API 호출 없이 구조 확인
    # 주의: 실제 실행 시 FinanceDataReader 네트워크 연결 필요
    print("multi_runner 모듈 구조 검증 완료")
    print(f"MAX_PARALLEL_WORKERS = {MAX_PARALLEL_WORKERS}")
```

**Step 7: main.py 업데이트 — 멀티 종목 진화 시 multi_runner 사용**

`main.py`의 `main()` 함수에서 `--evolve` 모드의 기존 for 루프를 `multi_runner`로 교체한다.

```python
# main.py 수정 위치: run_evolve_mode 하단, main() 함수 내 if args.evolve 블록

# 기존 코드 (교체 대상):
# for code in codes:
#     try:
#         run_evolve_mode(code, args.start, args.end, args.generations)
#     except ...

# 교체 코드:
from engine.multi_runner import run_sequential, print_multi_summary

if args.evolve:
    print(f"총 {len(codes)}개 종목 AI 전략 진화 시작 ({args.generations}세대)")
    results = run_sequential(
        codes=codes,
        start=args.start,
        end=args.end,
        generations=args.generations,
    )
    print_multi_summary(results)
```

**Step 8: CLI 검증**

```bash
# 단일 종목 (기존 동작 유지 확인)
python main.py --codes 005930 --evolve --generations 2

# 멀티 종목 순차 실행
python main.py --codes 005930,000660 --evolve --generations 2

# 잘못된 종목 코드 포함 시 에러 메시지 확인
python main.py --codes 005930,ABCDEF --evolve --generations 2
```

예상 출력:
```
총 2개 종목 AI 전략 진화 시작 (2세대)

[1/2] 005930 진화 시작...
  [005930] 250거래일 수집 완료
  [005930] 완료

[2/2] 000660 진화 시작...
  [000660] 250거래일 수집 완료
  [000660] 완료

============================================================
멀티 종목 실행 요약 (2개 종목)
============================================================
    종목 |       상태 |     최고수익률 |     채택세대
------------------------------------------------------------
  000660 |       완료 |       5.23%   |       1세대
  005930 |       완료 |       3.17%   |       2세대
```

**Step 9: 커밋**

```bash
git add engine/multi_runner.py main.py
git commit -m "feat: 멀티 종목 순차/병렬 진화 실행기 추가 (engine/multi_runner.py)"
```

---

## Task 2: app.py — 종목별 동적 탭 분리 (F-03-7)

**목표:** 진화 결과가 있는 종목 수만큼 탭을 동적으로 생성하고, 각 탭에 해당 종목의 차트/Diff/로그를 표시한다.

**파일:**
- 수정: `app.py`

**배경 이해:**
- 현재 `app.py`는 `st.selectbox`로 종목을 선택한다 (`"chart_code_select"` 키).
- `st.session_state.evolution_results`는 `{code: List[GenerationResult]}` 딕셔너리다.
- `st.tabs(labels)` 는 탭 레이블 리스트를 받아 탭 컨텍스트 리스트를 반환한다.

**Step 1: 기존 탭 구조 파악**

현재 `app.py` 구조:
```python
tab_chart, tab_diff, tab_log = st.tabs(["수익률 차트", "코드 Diff", "AI 로그"])
```
이 구조를 종목별 중첩 탭으로 교체한다.

**Step 2: 종목별 탭 생성 함수 작성**

`app.py` 내 헬퍼 함수로 추가:

```python
def render_stock_tab(code: str) -> None:
    """
    단일 종목의 차트, Diff, AI 로그를 3개 내부 탭으로 렌더링한다.

    Args:
        code: 종목 코드 (6자리 숫자)
    """
    inner_tab_chart, inner_tab_diff, inner_tab_log = st.tabs(
        ["수익률 차트", "코드 Diff", "AI 로그"]
    )

    # ── 내부 Tab 1: 수익률 차트 ──
    with inner_tab_chart:
        results = st.session_state.evolution_results.get(code, [])
        if not results:
            st.info("진화 결과가 없습니다.")
        else:
            gen_labels = [f"{r.generation}세대" for r in results]
            returns = [r.total_return for r in results]
            colors = ["#2ecc71" if r.adopted else "#e74c3c" for r in results]

            fig_bar = go.Figure()
            fig_bar.add_trace(go.Bar(
                x=gen_labels,
                y=returns,
                marker_color=colors,
                text=[f"{v:.2f}%" for v in returns],
                textposition="outside",
                name="세대별 수익률",
            ))
            fig_bar.update_layout(
                title=f"[{code}] 세대별 총 수익률 (초록=채택, 빨강=롤백)",
                xaxis_title="세대",
                yaxis_title="수익률 (%)",
                height=350,
                showlegend=False,
            )
            st.plotly_chart(fig_bar, use_container_width=True, key=f"chart_{code}")

            # 세대별 지표 테이블
            table_data = {
                "세대": [r.generation for r in results],
                "수익률 (%)": [f"{r.total_return:.2f}" for r in results],
                "최대낙폭 (%)": [f"{r.max_drawdown:.2f}" for r in results],
                "거래 횟수": [r.trade_count for r in results],
                "승률 (%)": [f"{r.win_rate:.1f}" for r in results],
                "채택": ["✅ 채택" if r.adopted else "↩ 롤백" for r in results],
            }
            st.dataframe(
                pd.DataFrame(table_data),
                use_container_width=True,
                hide_index=True,
                key=f"table_{code}",
            )

    # ── 내부 Tab 2: 코드 Diff ──
    with inner_tab_diff:
        versions = st.session_state.strategy_versions.get(code, [])
        if len(versions) < 2:
            st.info("비교할 버전이 2개 이상 필요합니다. 진화를 실행해주세요.")
        else:
            version_labels = [
                f"v{i} ({'기본' if i == 0 else f'{i}세대'})"
                for i in range(len(versions))
            ]
            col1, col2 = st.columns(2)
            with col1:
                from_ver = st.selectbox(
                    "이전 버전",
                    range(len(versions)),
                    format_func=lambda i: version_labels[i],
                    key=f"diff_from_{code}",
                )
            with col2:
                to_ver = st.selectbox(
                    "현재 버전",
                    range(len(versions)),
                    index=len(versions) - 1,
                    format_func=lambda i: version_labels[i],
                    key=f"diff_to_{code}",
                )

            if from_ver == to_ver:
                st.info("서로 다른 버전을 선택해주세요.")
            else:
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
                streamlit.components.v1.html(
                    html_with_style, height=600, scrolling=True
                )

    # ── 내부 Tab 3: AI 로그 ──
    with inner_tab_log:
        log_lines = st.session_state.ai_logs.get(code, [])
        results_log = st.session_state.evolution_results.get(code, [])

        if log_lines:
            with st.expander("전체 실행 로그 보기", expanded=False):
                st.code("\n".join(log_lines), language=None)

        if results_log:
            st.subheader("세대별 진화 결과 요약")
            cols = st.columns(min(len(results_log), 4))
            for i, result in enumerate(results_log):
                col = cols[i % len(cols)]
                with col:
                    status_icon = "✅ 채택" if result.adopted else "↩ 롤백"
                    delta_color = "normal" if result.adopted else "inverse"
                    with st.container(border=True):
                        st.metric(
                            label=f"{result.generation}세대 [{status_icon}]",
                            value=f"{result.total_return:.2f}%",
                            delta=f"승률 {result.win_rate:.1f}%",
                            delta_color=delta_color,
                        )
                        st.caption(
                            f"낙폭: {result.max_drawdown:.2f}% | 거래: {result.trade_count}회"
                        )

        log_file = Path(f"logs/evolution_{code}.json")
        if log_file.exists():
            st.divider()
            with st.expander(f"진화 이력 JSON ({log_file.name})", expanded=False):
                try:
                    log_data = json.loads(log_file.read_text(encoding="utf-8"))
                    st.json(log_data)
                except Exception:
                    st.code(log_file.read_text(encoding="utf-8"))
```

**Step 3: 기존 탭 구조 교체**

`app.py`에서 기존 `tab_chart, tab_diff, tab_log = st.tabs(...)` 이하 블록 전체를 다음으로 교체:

```python
# ── 종목별 동적 탭 ────────────────────────────────────────────────────────
if not st.session_state.evolution_results:
    st.info("Sidebar에서 종목 코드를 입력하고 '진화 시작'을 클릭하세요.")
else:
    codes_with_results = list(st.session_state.evolution_results.keys())

    # 종목 수 상한 경고 (10개 초과 시)
    if len(codes_with_results) > 10:
        st.warning("종목 수가 10개를 초과합니다. 처음 10개 종목만 표시합니다.")
        codes_with_results = codes_with_results[:10]

    # 동적 탭 생성: 탭 레이블 = 종목 코드
    stock_tabs = st.tabs(codes_with_results)
    for tab, code in zip(stock_tabs, codes_with_results):
        with tab:
            render_stock_tab(code)
```

**Step 4: 커밋**

```bash
git add app.py
git commit -m "feat: 진화 결과 종목별 동적 탭 분리 (F-03-7)"
```

---

## Task 3: app.py — 성과 비교 테이블 추가 (F-03-8)

**목표:** 종목별 탭 위(또는 상단 섹션)에 전 종목 백테스팅 결과를 비교하는 테이블을 표시한다.

**파일:**
- 수정: `app.py`

**Step 1: 성과 비교 테이블 렌더링 함수 작성**

```python
def render_comparison_table() -> None:
    """
    전 종목 성과를 한눈에 비교하는 테이블을 렌더링한다.

    session_state.evolution_results에 데이터가 있을 때만 표시한다.
    컬럼: 종목코드, 최고수익률(%), 최대낙폭(%), 총거래횟수, 최고승률(%), 채택세대수, 상태
    수익률 내림차순 정렬.
    """
    if not st.session_state.evolution_results:
        return

    st.subheader("전 종목 성과 비교")

    rows = []
    for code, results in st.session_state.evolution_results.items():
        adopted = [r for r in results if r.adopted]
        best_return = max((r.total_return for r in adopted), default=0.0)
        best_win_rate = max((r.win_rate for r in adopted), default=0.0)
        # 최대낙폭: 전 세대 중 가장 낮은 값 (음수, 절댓값이 클수록 위험)
        worst_drawdown = min(
            (r.max_drawdown for r in results), default=0.0
        )
        total_trades = sum(r.trade_count for r in results)

        rows.append({
            "종목코드": code,
            "최고수익률 (%)": round(best_return, 2),
            "최대낙폭 (%)": round(worst_drawdown, 2),
            "총거래횟수": total_trades,
            "최고승률 (%)": round(best_win_rate, 1),
            "채택세대수": len(adopted),
            "상태": "완료" if results else "미실행",
        })

    if not rows:
        st.info("비교할 결과가 없습니다.")
        return

    df_compare = pd.DataFrame(rows).sort_values(
        by="최고수익률 (%)", ascending=False
    ).reset_index(drop=True)

    st.dataframe(
        df_compare,
        use_container_width=True,
        hide_index=True,
        column_config={
            "최고수익률 (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "최대낙폭 (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "최고승률 (%)": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )
```

**Step 2: 메인 영역 상단에 비교 테이블 배치**

종목별 동적 탭 블록 바로 위에 삽입:

```python
# ── 성과 비교 테이블 (종목별 탭 위에 배치) ────────────────────────────────
render_comparison_table()

st.divider()

# ── 종목별 동적 탭 ────────────────────────────────────────────────────────
if not st.session_state.evolution_results:
    ...
```

**Step 3: 커밋**

```bash
git add app.py
git commit -m "feat: 전 종목 성과 비교 테이블 추가 (F-03-8)"
```

---

## Task 4: 에러 핸들링 강화

**목표:** 네트워크 오류 재시도, AI 코드 실행 실패 안전 폴백, 메모리 상한 보호를 강화한다.

**파일:**
- 수정: `utils/data_fetcher.py` (재시도 로직 확인/강화)
- 수정: `engine/multi_runner.py` (종목 수 상한 적용)
- 수정: `app.py` (EnvironmentError 구분 처리)

**Step 1: data_fetcher.py 재시도 로직 확인**

`utils/data_fetcher.py`를 읽어 재시도 로직이 있는지 확인한다.
없다면 아래 패턴으로 보강한다:

```python
import time

def fetch_stock_data(code: str, start: str, end: str, retries: int = 3) -> pd.DataFrame:
    """
    FinanceDataReader로 일봉 데이터를 수집한다.
    네트워크 오류 시 최대 retries회 재시도한다.

    Args:
        code: 종목 코드 (6자리 숫자)
        start: 시작일 (YYYY-MM-DD)
        end: 종료일 (YYYY-MM-DD)
        retries: 재시도 횟수 (기본값: 3)

    Returns:
        pd.DataFrame: Open, High, Low, Close, Volume 컬럼 포함

    Raises:
        ConnectionError: retries 회 모두 실패 시
        ValueError: 데이터가 비어있는 경우
    """
    import FinanceDataReader as fdr

    last_error = None
    for attempt in range(1, retries + 1):
        try:
            df = fdr.DataReader(code, start, end)
            if df.empty:
                raise ValueError(f"[{code}] 데이터가 없습니다. 종목 코드를 확인해주세요.")
            return df
        except ValueError:
            raise
        except Exception as e:
            last_error = e
            if attempt < retries:
                wait_sec = attempt * 2  # 2초, 4초 지수 백오프
                print(f"  [{code}] 데이터 수집 실패 (시도 {attempt}/{retries}), {wait_sec}초 후 재시도...")
                time.sleep(wait_sec)

    raise ConnectionError(
        f"[{code}] 데이터 수집 {retries}회 모두 실패: {last_error}"
    )
```

**Step 2: multi_runner.py 종목 수 상한 적용**

```python
# run_sequential, run_parallel 상단에 추가
MAX_CODES = 10  # 종목 수 상한 (메모리 보호)

def run_sequential(codes, ...):
    if len(codes) > MAX_CODES:
        print(f"  경고: 종목 수({len(codes)})가 상한({MAX_CODES})을 초과합니다. 처음 {MAX_CODES}개만 처리합니다.")
        codes = codes[:MAX_CODES]
    ...
```

**Step 3: app.py EnvironmentError 구분 처리**

진화 실행 핸들러에서 API 키 오류와 일반 오류를 구분한다:

```python
except EnvironmentError:
    st.error(
        "ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다. "
        "`export ANTHROPIC_API_KEY='your-key'`를 실행하거나 "
        "**데모 모드**에서 체험해보세요."
    )
    # 이후 진화 루프 중단
    break
except ConnectionError as e:
    st.warning(f"[{code}] 네트워크 오류: {e}. 이 종목을 건너뜁니다.")
    continue
except Exception as e:
    st.error(f"[{code}] 예상치 못한 오류: {e}")
    continue
```

**Step 4: 커밋**

```bash
git add utils/data_fetcher.py engine/multi_runner.py app.py
git commit -m "fix: 에러 핸들링 강화 — 네트워크 재시도, 종목 수 상한, API 키 오류 구분"
```

---

## Task 5: 데모 모드 구현

**목표:** `ANTHROPIC_API_KEY` 미설정 시 또는 `--demo` CLI 옵션 사용 시 미리 저장된 샘플 데이터로 대시보드와 CLI를 체험할 수 있다.

**파일:**
- 생성: `demo/demo_data.py` — 샘플 데이터 생성기
- 수정: `main.py` — `--demo` 옵션 추가
- 수정: `app.py` — API 키 미설정 시 데모 모드 자동 진입

**Step 1: demo_data.py 작성**

```python
# demo/demo_data.py
"""
데모 모드용 샘플 데이터 생성기.

실제 FinanceDataReader 호출 없이 미리 정의된 샘플 종목 데이터와
AI 진화 결과를 반환한다.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.evolution import GenerationResult


# 데모 종목 목록
DEMO_CODES = ["005930", "000660", "035420"]


def make_demo_df(code: str, n_days: int = 250) -> pd.DataFrame:
    """
    가상의 일봉 데이터 DataFrame을 생성한다.

    Args:
        code: 종목 코드 (시드값으로 사용)
        n_days: 거래일 수

    Returns:
        Open, High, Low, Close, Volume 컬럼 포함 DataFrame
    """
    rng = np.random.default_rng(seed=int(code))
    dates = pd.bdate_range("2024-01-02", periods=n_days)
    # 무작위 워크로 가격 시뮬레이션
    returns = rng.normal(0.0005, 0.015, n_days)
    base_price = {"005930": 70000, "000660": 130000, "035420": 180000}.get(code, 50000)
    close = base_price * np.cumprod(1 + returns)
    df = pd.DataFrame(
        {
            "Open": close * (1 + rng.uniform(-0.005, 0.005, n_days)),
            "High": close * (1 + rng.uniform(0.005, 0.015, n_days)),
            "Low": close * (1 - rng.uniform(0.005, 0.015, n_days)),
            "Close": close,
            "Volume": rng.integers(500_000, 5_000_000, n_days),
        },
        index=dates,
    )
    return df


def make_demo_history(code: str, generations: int = 3) -> list[GenerationResult]:
    """
    데모용 진화 이력을 생성한다.

    Args:
        code: 종목 코드 (시드값으로 사용)
        generations: 세대 수

    Returns:
        GenerationResult 리스트
    """
    rng = np.random.default_rng(seed=int(code) + 1)
    history = []
    prev_return = rng.uniform(-5.0, 5.0)

    for gen in range(1, generations + 1):
        new_return = prev_return + rng.uniform(-3.0, 5.0)
        adopted = new_return > prev_return
        history.append(
            GenerationResult(
                generation=gen,
                total_return=round(new_return, 2),
                max_drawdown=round(rng.uniform(-15.0, -3.0), 2),
                trade_count=int(rng.integers(5, 30)),
                win_rate=round(rng.uniform(40.0, 70.0), 1),
                adopted=adopted,
            )
        )
        if adopted:
            prev_return = new_return

    return history


def make_demo_strategy_versions(code: str, n_versions: int = 3) -> list[str]:
    """
    데모용 전략 코드 버전 목록을 반환한다.

    Args:
        code: 종목 코드
        n_versions: 버전 수 (기본 + n_versions 세대)

    Returns:
        전략 코드 문자열 리스트
    """
    base_code = f'''"""
{code} 종목 기본 이동평균 교차 전략 (데모).
"""
import pandas as pd

def generate_signals(df: pd.DataFrame) -> pd.Series:
    """단기(5일) vs 장기(20일) 이동평균 교차 전략."""
    short_ma = df["Close"].rolling(5).mean()
    long_ma = df["Close"].rolling(20).mean()
    signals = pd.Series(0, index=df.index)
    signals[short_ma > long_ma] = 1
    signals[short_ma <= long_ma] = -1
    return signals
'''
    evolved_code = f'''"""
{code} 종목 AI 진화 전략 v{{gen}} (데모).
"""
import pandas as pd

def generate_signals(df: pd.DataFrame) -> pd.Series:
    """RSI + 볼린저 밴드 복합 전략 (세대 {{gen}})."""
    close = df["Close"]
    # RSI 계산
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / (loss + 1e-9)
    rsi = 100 - (100 / (1 + rs))
    # 볼린저 밴드
    ma20 = close.rolling(20).mean()
    std20 = close.rolling(20).std()
    upper = ma20 + 2 * std20
    lower = ma20 - 2 * std20
    signals = pd.Series(0, index=df.index)
    signals[(rsi < 30) & (close < lower)] = 1   # 과매도 + 하단 돌파 -> 매수
    signals[(rsi > 70) & (close > upper)] = -1  # 과매수 + 상단 돌파 -> 매도
    return signals
'''
    versions = [base_code]
    for gen in range(1, n_versions + 1):
        versions.append(evolved_code.format(gen=gen))
    return versions
```

**Step 2: main.py에 --demo 옵션 추가**

```python
# parse_args() 함수에 추가
parser.add_argument(
    "--demo",
    action="store_true",
    help="데모 모드: API 키 없이 샘플 데이터로 실행",
)

# main() 함수 최상단에 데모 모드 분기 추가
def main() -> None:
    args = parse_args()

    # 데모 모드
    if args.demo:
        from demo.demo_data import DEMO_CODES, make_demo_df, make_demo_history
        print("[데모 모드] API 키 없이 샘플 데이터로 실행합니다.")
        print(f"데모 종목: {', '.join(DEMO_CODES)}")
        for code in DEMO_CODES:
            history = make_demo_history(code, generations=3)
            print(f"\n[{code}] 데모 진화 결과:")
            from engine.evolution import print_evolution_summary
            print_evolution_summary(code, history)
        print("\n[데모 완료] 실제 실행은 ANTHROPIC_API_KEY 설정 후 --evolve 옵션을 사용하세요.")
        return

    # 기존 로직 유지 ...
```

**Step 3: app.py 데모 모드 자동 감지**

`app.py` 상단 session_state 초기화 블록에 추가:

```python
import os

# 데모 모드 자동 감지: ANTHROPIC_API_KEY 미설정 시
IS_DEMO = not bool(os.environ.get("ANTHROPIC_API_KEY"))

if "demo_loaded" not in st.session_state:
    st.session_state.demo_loaded = False
```

타이틀 아래에 데모 모드 배너 추가:

```python
if IS_DEMO and not st.session_state.demo_loaded:
    st.warning(
        "ANTHROPIC_API_KEY가 설정되지 않아 **데모 모드**로 실행 중입니다. "
        "샘플 데이터를 불러와 대시보드를 체험하세요."
    )
    if st.button("데모 데이터 불러오기", key="load_demo"):
        from demo.demo_data import DEMO_CODES, make_demo_history, make_demo_strategy_versions
        for code in DEMO_CODES:
            st.session_state.evolution_results[code] = make_demo_history(code, 3)
            st.session_state.strategy_versions[code] = make_demo_strategy_versions(code)
            st.session_state.ai_logs[code] = [
                f"[데모] {code} 종목 AI 전략 진화 시뮬레이션 (실제 API 미사용)",
                f"[데모] 1세대: 이동평균 교차 전략 기반",
                f"[데모] 2세대: RSI + 볼린저 밴드 복합 전략",
                f"[데모] 3세대: 최적화 완료",
            ]
        st.session_state.demo_loaded = True
        st.rerun()
elif IS_DEMO and st.session_state.demo_loaded:
    st.info("데모 모드 실행 중 — 실제 AI 진화를 사용하려면 ANTHROPIC_API_KEY를 설정하세요.")
```

**Step 4: demo 디렉토리 초기화**

```bash
# demo/__init__.py 생성 (빈 파일)
touch demo/__init__.py
```

**Step 5: CLI 데모 검증**

```bash
python main.py --demo
```

예상 출력:
```
[데모 모드] API 키 없이 샘플 데이터로 실행합니다.
데모 종목: 005930, 000660, 035420

[005930] 데모 진화 결과:
============================================================
[005930] 진화 완료 요약
============================================================
...
```

**Step 6: 커밋**

```bash
git add demo/ main.py app.py
git commit -m "feat: 데모 모드 구현 (--demo CLI, API 키 미설정 시 앱 자동 감지)"
```

---

## Task 6: 코드 정리 및 README.md 작성

**목표:** 전체 코드의 한국어 docstring을 확인하고, 설정값 상수화, README.md 작성으로 프로젝트를 완성한다.

**파일:**
- 수정: `engine/backtester.py` (상수 위치 확인)
- 생성: `README.md`

**Step 1: 설정값 상수화 확인**

`engine/backtester.py` 에 이미 상수가 정의되어 있다:
```python
COMMISSION_RATE = 0.00015   # 수수료 0.015%
TAX_RATE = 0.002            # 세금 0.20%
PRICE_LIMIT_RATIO = 0.30    # 상하한가 ±30%
```

`engine/multi_runner.py` 에 추가:
```python
MAX_PARALLEL_WORKERS = 3    # ThreadPoolExecutor 최대 워커 수
MAX_CODES = 10              # 종목 수 상한
```

**Step 2: README.md 작성**

```markdown
# AI 퀀트 트레이더 — 한국 주식 자가 진화형 매매 전략 시스템

Claude AI가 한국 주식 종목별 최적 매매 전략을 자동으로 생성하고 진화시키는 퀀트 시스템입니다.

## 주요 기능

- FinanceDataReader 기반 한국 주식(KRX) 일봉 데이터 수집
- Claude AI가 종목 특성을 분석하여 전략 코드를 자동 생성
- 세대별 백테스팅으로 더 나은 전략을 자동 채택
- Streamlit 대시보드: 수익률 차트, 코드 Diff, AI 로그, 종목 간 비교
- 멀티 종목 순차/병렬 진화 지원
- API 키 없이 체험 가능한 데모 모드

## 설치

```bash
# Python 3.11 이상 권장
pip install -r requirements.txt
```

## 환경 설정

```bash
# Claude API 키 설정 (진화 모드 필수)
export ANTHROPIC_API_KEY='your-api-key-here'
```

## 사용 방법

### CLI 모드

```bash
# 단일 종목 백테스팅
python main.py --codes 005930

# 멀티 종목 백테스팅
python main.py --codes 005930,000660,035420

# AI 전략 진화 모드 (3세대)
python main.py --codes 005930 --evolve --generations 3

# 멀티 종목 진화 (3종목 × 3세대)
python main.py --codes 005930,000660,035420 --evolve --generations 3

# 데모 모드 (API 키 불필요)
python main.py --demo
```

### 대시보드 모드

```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 접속

- API 키 미설정 시 데모 모드 자동 진입
- Sidebar에서 종목 코드 입력 후 "진화 시작" 클릭

## 프로젝트 구조

```
EvaluationStockTrader/
  main.py                # CLI 진입점
  app.py                 # Streamlit 대시보드
  requirements.txt
  demo/
    demo_data.py         # 데모 모드 샘플 데이터
  engine/
    backtester.py        # 백테스팅 엔진 (KRX 수수료/세금 반영)
    evolution.py         # AI 진화 루프
    multi_runner.py      # 멀티 종목 실행기
    strategy_loader.py   # 동적 전략 로더
  ai/
    claude_client.py     # Claude API 클라이언트
    strategy_generator.py
  utils/
    stock_code.py        # 6자리 종목 코드 검증
    data_fetcher.py      # FinanceDataReader 래핑
    stock_analyzer.py    # 종목 특성 분석
  strategies/
    strategy_default.py  # 기본 이동평균 교차 전략
    strategy_{code}.py   # AI 생성 종목별 전략 (동적)
    history/             # 전략 버전 이력
  logs/
    evolution_{code}.json
```

## 한국 주식 거래 비용 (KRX 기준)

| 항목 | 비율 |
|------|------|
| 매수 수수료 | 0.015% |
| 매도 수수료 | 0.015% |
| 매도 세금 | 0.20% |
| 상하한가 | ±30% |

## 주의사항

- 이 시스템은 교육/연구 목적으로 제작되었습니다.
- 실제 투자에 사용하기 전 충분한 검증을 권장합니다.
- Claude API 사용 비용이 발생합니다 (세대 수, 종목 수에 비례).
```

**Step 3: 전체 docstring 검토**

각 모듈의 docstring이 한국어로 작성되어 있는지 확인한다.
누락된 함수가 있으면 아래 형식으로 추가:

```python
def function_name(arg: type) -> type:
    """
    함수 역할을 한 줄로 설명한다.

    Args:
        arg: 인자 설명

    Returns:
        반환값 설명

    Raises:
        ExceptionType: 예외 발생 조건
    """
```

**Step 4: 커밋**

```bash
git add README.md engine/backtester.py engine/multi_runner.py
git commit -m "docs: README.md 작성 및 설정값 상수화 정리"
```

---

## Playwright MCP 검증 시나리오 (sprint-close 시점 자동 실행)

```
# 1. 대시보드 접속 (API 키 미설정 상태)
browser_navigate -> http://localhost:8501
browser_snapshot -> 데모 모드 배너 확인
browser_click -> "데모 데이터 불러오기" 버튼
browser_snapshot -> 종목별 탭(005930, 000660, 035420) 생성 확인

# 2. 성과 비교 테이블 확인
browser_snapshot -> 테이블에 종목코드, 최고수익률, 최대낙폭, 채택세대수 컬럼 확인

# 3. 종목별 탭 전환
browser_click -> "005930" 탭
browser_snapshot -> 삼성전자 수익률 차트 표시 확인
browser_click -> "000660" 탭
browser_snapshot -> SK하이닉스 수익률 차트 표시 확인

# 4. 공통 검증
browser_console_messages(level: "error") -> 콘솔 에러 없음 확인
```

---

## 예상 산출물

Sprint 4 완료 시 생성/수정되는 파일 목록:

| 파일 | 유형 | 설명 |
|------|------|------|
| `engine/multi_runner.py` | 신규 | 멀티 종목 순차/병렬 실행기 |
| `demo/__init__.py` | 신규 | demo 패키지 초기화 |
| `demo/demo_data.py` | 신규 | 데모 모드 샘플 데이터 생성기 |
| `app.py` | 수정 | 동적 탭, 성과 비교 테이블, 데모 모드 배너 |
| `main.py` | 수정 | `--demo` 옵션, multi_runner 연동 |
| `utils/data_fetcher.py` | 수정 | 재시도 로직 강화 |
| `README.md` | 신규 | 설치/실행 가이드 문서 |

---

## 기술 참고 사항

### concurrent.futures 사용 패턴

```python
# ThreadPoolExecutor 기본 패턴
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    futures = {executor.submit(fn, arg): arg for arg in args}
    for future in concurrent.futures.as_completed(futures):
        result = future.result()  # 예외는 여기서 발생
```

### Streamlit 동적 탭 패턴

```python
# 탭 레이블 리스트로 동적 생성
tab_list = st.tabs(["종목A", "종목B", "종목C"])
for tab, code in zip(tab_list, codes):
    with tab:
        st.write(f"{code} 내용")
```

### Streamlit 위젯 key 중복 방지

동적 탭 내부에서 위젯을 사용할 때 종목 코드를 key 접미사로 사용한다:
```python
st.selectbox("선택", options, key=f"widget_{code}")
st.plotly_chart(fig, key=f"chart_{code}")
```
