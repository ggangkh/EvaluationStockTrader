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
