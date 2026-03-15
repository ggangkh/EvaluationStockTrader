"""
한국 주식 자가 진화형 퀀트 시스템 CLI 진입점.

사용법:
    # 기본 백테스팅 (Sprint 1)
    python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31

    # AI 전략 진화 모드 (Sprint 2)
    python main.py --codes 005930 --evolve --generations 3
    python main.py --codes 005930,000660 --evolve --generations 5

    # 병렬 처리 (Sprint 4)
    python main.py --codes 005930,000660,035420 --parallel

    # 데모 모드 (Sprint 4, API 키 불필요)
    python main.py --demo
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
        default=None,
        help="종목 코드 (콤마 구분, 예: 005930,000660). --demo 옵션 사용 시 불필요",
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
    parser.add_argument(
        "--parallel",
        action="store_true",
        help="복수 종목 병렬 처리 활성화 (기본값: 순차 처리)",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="데모 모드: ANTHROPIC_API_KEY 없이 샘플 데이터로 실행",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="백테스팅 결과 CSV를 저장할 디렉토리 경로 (예: results/)",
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
    return result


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

    # 데모 모드
    if args.demo:
        from demo.demo_data import DEMO_CODES, make_demo_history
        from engine.evolution import print_evolution_summary
        print("[데모 모드] API 키 없이 샘플 데이터로 실행합니다.")
        print(f"데모 종목: {', '.join(DEMO_CODES)}")
        for code in DEMO_CODES:
            history = make_demo_history(code, generations=3)
            print(f"\n[{code}] 데모 진화 결과:")
            print_evolution_summary(code, history)
        print("\n[데모 완료] 실제 실행은 ANTHROPIC_API_KEY 설정 후 --evolve 옵션을 사용하세요.")
        return

    # --demo 없이 --codes 없으면 에러
    if not args.codes:
        print("오류: --codes 옵션이 필요합니다. (데모 모드: --demo 사용)", file=sys.stderr)
        sys.exit(1)

    # 종목 코드 검증
    try:
        codes = parse_stock_codes(args.codes)
    except ValueError as e:
        print(f"오류: {e}", file=sys.stderr)
        sys.exit(1)

    if args.evolve:
        from engine.multi_runner import run_sequential, run_parallel, print_multi_summary
        print(f"총 {len(codes)}개 종목 AI 전략 진화 시작 ({args.generations}세대)")
        if args.parallel:
            print("  병렬 모드 활성화")
            results = run_parallel(
                codes=codes,
                start=args.start,
                end=args.end,
                generations=args.generations,
            )
        else:
            results = run_sequential(
                codes=codes,
                start=args.start,
                end=args.end,
                generations=args.generations,
            )
        print_multi_summary(results)
    else:
        if args.parallel:
            print(f"총 {len(codes)}개 종목 병렬 백테스팅 시작")
            from engine.multi_runner import run_parallel, print_multi_summary
            # 백테스팅 전용 병렬 실행 (진화 없이 기본 전략으로)
            # 진화 없이 백테스팅만 할 경우 순차 처리와 동일하게 처리
            print("  [참고] --parallel은 --evolve와 함께 사용 시 병렬 진화가 활성화됩니다.")
            print(f"총 {len(codes)}개 종목 백테스팅 시작")
            for code in codes:
                try:
                    run_single_backtest(code, args.start, args.end)
                except (ValueError, ConnectionError) as e:
                    print(f"  오류 [{code}]: {e}", file=sys.stderr)
                    continue
        else:
            print(f"총 {len(codes)}개 종목 백테스팅 시작")
            for code in codes:
                try:
                    result = run_single_backtest(code, args.start, args.end)
                    if args.output and result is not None:
                        from engine.result_exporter import ResultExporter
                        exporter = ResultExporter(output_dir=args.output)
                        saved_path = exporter.save(code=code, result=result)
                        print(f"  결과 저장 완료: {saved_path}")
                except (ValueError, ConnectionError) as e:
                    print(f"  오류 [{code}]: {e}", file=sys.stderr)
                    continue

    print(f"\n완료")


if __name__ == "__main__":
    main()
