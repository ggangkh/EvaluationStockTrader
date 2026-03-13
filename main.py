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
