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
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional

import pandas as pd

from ai.claude_client import ClaudeClient
from ai.strategy_generator import save_strategy, STRATEGIES_DIR, HISTORY_DIR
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
        generation: 롤백 대상 세대 번호

    Returns:
        True이면 롤백 성공, False이면 이력 파일 없어 롤백 불가
    """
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
