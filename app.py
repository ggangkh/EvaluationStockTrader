"""
한국 주식 자가 진화형 퀀트 시스템 - Streamlit 대시보드.

실행 방법:
    streamlit run app.py

주요 구조:
    - Sidebar: 종목 코드 입력, 세대 수 슬라이더, 진화 시작 버튼
    - 성과 비교 테이블: 전 종목 결과 요약 (수익률 내림차순)
    - 종목별 동적 탭: 각 종목의 수익률 차트, 코드 Diff, AI 로그
    - 데모 모드: ANTHROPIC_API_KEY 미설정 시 자동 감지
"""
import contextlib
import difflib
import io
import json
import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1

from engine.evolution import GenerationResult, run_evolution
from utils.data_fetcher import fetch_stock_data
from utils.stock_code import parse_stock_codes

# ── 페이지 설정 (반드시 첫 번째 Streamlit 호출) ──────────────────────────
st.set_page_config(
    page_title="AI 퀀트 트레이더",
    page_icon="📈",
    layout="wide",
)

# ── 데모 모드 자동 감지: ANTHROPIC_API_KEY 미설정 시 ─────────────────────
IS_DEMO = not bool(os.environ.get("ANTHROPIC_API_KEY"))

# ── session_state 초기화 ─────────────────────────────────────────────────
if "evolution_results" not in st.session_state:
    st.session_state.evolution_results = {}   # {code: List[GenerationResult]}
if "ai_logs" not in st.session_state:
    st.session_state.ai_logs = {}             # {code: List[str]}
if "strategy_versions" not in st.session_state:
    st.session_state.strategy_versions = {}  # {code: List[str]} 전략 코드 버전 목록
if "last_code" not in st.session_state:
    st.session_state.last_code = ""
if "demo_loaded" not in st.session_state:
    st.session_state.demo_loaded = False


# ── 헬퍼 함수 ────────────────────────────────────────────────────────────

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


def run_evolution_with_log(
    code: str,
    start: str,
    end: str,
    generations: int,
) -> tuple[list[GenerationResult], list[str], list[str]]:
    """
    진화 루프를 실행하고 세대별 결과, 콘솔 로그, 전략 코드 버전을 반환한다.

    evolution.py를 수정하지 않고 contextlib.redirect_stdout으로
    콘솔 출력을 캡처하는 wrapping 함수다.

    Args:
        code: 종목 코드 (6자리 숫자)
        start: 백테스팅 시작일 (YYYY-MM-DD)
        end: 백테스팅 종료일 (YYYY-MM-DD)
        generations: 진화 세대 수

    Returns:
        (GenerationResult 리스트, 콘솔 로그 텍스트 리스트, 전략 코드 버전 리스트) 튜플.
        전략 코드 버전 리스트: [v0(기본), v1, v2, ...] 순서로 각 세대 전략 코드 문자열.
    """
    strategy_versions: list[str] = []

    # v0: 진화 전 기본 전략 코드 캡처
    base_strategy_path = Path(f"strategies/strategy_{code}.py")
    default_path = Path("strategies/strategy_default.py")
    initial_path = base_strategy_path if base_strategy_path.exists() else default_path
    strategy_versions.append(initial_path.read_text(encoding="utf-8"))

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

    # 세대별 전략 코드 버전 캡처 (진화 후)
    history_dir = Path("strategies/history")
    for gen in range(1, generations + 1):
        version_path = history_dir / f"strategy_{code}_v{gen}.py"
        current_path = Path(f"strategies/strategy_{code}.py")
        if version_path.exists():
            strategy_versions.append(version_path.read_text(encoding="utf-8"))
        elif current_path.exists():
            strategy_versions.append(current_path.read_text(encoding="utf-8"))

    return history, log_lines, strategy_versions


# ── 타이틀 ───────────────────────────────────────────────────────────────
st.title("AI 퀀트 트레이더 — 자가 진화형 매매 전략")
st.caption("한국 주식 종목을 입력하면 Claude AI가 최적 매매 전략을 자동 진화시킵니다.")

# ── 데모 모드 배너 ────────────────────────────────────────────────────────
if IS_DEMO and not st.session_state.demo_loaded:
    st.warning(
        "ANTHROPIC_API_KEY가 설정되지 않아 **데모 모드**로 실행 중입니다. "
        "샘플 데이터를 불러와 대시보드를 체험하세요."
    )
    if st.button("데모 데이터 불러오기", key="load_demo"):
        from demo.demo_data import DEMO_CODES, make_demo_history, make_demo_strategy_versions, get_demo_logs
        for code in DEMO_CODES:
            st.session_state.evolution_results[code] = make_demo_history(code, 3)
            st.session_state.strategy_versions[code] = make_demo_strategy_versions(code)
            st.session_state.ai_logs[code] = get_demo_logs(code, 3)
        st.session_state.demo_loaded = True
        st.rerun()
elif IS_DEMO and st.session_state.demo_loaded:
    st.info("데모 모드 실행 중 — 실제 AI 진화를 사용하려면 ANTHROPIC_API_KEY를 설정하세요.")

# ── Sidebar: 종목 입력 및 설정 ───────────────────────────────────────────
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

    # 실시간 종목 코드 검증 피드백
    if stock_input:
        codes_preview, err_preview = validate_and_parse_codes(stock_input)
        if err_preview:
            st.error(f"오류: {err_preview}")
        else:
            st.success(f"유효한 종목 {len(codes_preview)}개: {', '.join(codes_preview)}")

    run_button = st.button(
        "진화 시작",
        type="primary",
        use_container_width=True,
    )

    st.divider()
    st.subheader("진화 상태")

    if st.session_state.evolution_results:
        for c, results in st.session_state.evolution_results.items():
            adopted_count = sum(1 for r in results if r.adopted)
            best_return = max((r.total_return for r in results), default=0.0)
            st.success(
                f"**{c}** — {len(results)}세대 완료 "
                f"({adopted_count}세대 채택, 최고 {best_return:.1f}%)"
            )
    else:
        st.info("아직 진화 실행 결과 없음")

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
                    st.write(
                        f"종목: {code} | 기간: {start_str} ~ {end_str} | 세대: {generations}"
                    )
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

# ── 종목별 탭 렌더링 헬퍼 함수 ────────────────────────────────────────────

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


# ── 성과 비교 테이블 및 종목별 동적 탭 ────────────────────────────────────

# 성과 비교 테이블 (종목별 탭 위에 배치)
render_comparison_table()

if st.session_state.evolution_results:
    st.divider()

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
