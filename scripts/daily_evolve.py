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
        logger.error(
            "EVOLVE_CODES 환경변수가 설정되지 않았습니다. "
            "예: export EVOLVE_CODES='005930,000660'"
        )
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

            if result is not None:
                # 진화 이력 목록에서 가장 최고 수익률 세대 결과 추출
                if isinstance(result, list) and result:
                    # run_evolution이 List[GenerationResult]를 반환하는 경우
                    adopted_list = [r for r in result if getattr(r, "adopted", False)]
                    best = max(adopted_list, key=lambda r: r.total_return) if adopted_list else result[-1]
                    logger.info(
                        f"[{code}] 완료 — "
                        f"채택 세대: {len(adopted_list)}개, "
                        f"최고 수익률: {best.total_return:.2f}%"
                    )
                else:
                    # BacktestResult-like 객체를 반환하는 경우
                    saved_path = exporter.save(code=code, result=result)
                    logger.info(
                        f"[{code}] 완료 — "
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
