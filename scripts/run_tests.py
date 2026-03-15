"""
테스트 게이트키퍼 스크립트.

--gate 모드: 10개 이상 통과 시 exit 0, 미달이면 exit 1.
일반 모드: pytest 결과를 그대로 반환.

사용법:
    python scripts/run_tests.py          # 전체 실행
    python scripts/run_tests.py --gate   # 게이트 모드
"""
import sys
import subprocess
import argparse
import re


GATE_THRESHOLD = 10  # 통과 기준 테스트 수


def run_pytest() -> tuple[int, str]:
    """pytest를 실행하고 (returncode, stdout) 반환."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    stdout = result.stdout or ""
    stderr = result.stderr or ""
    return result.returncode, stdout + stderr


def parse_passed_count(output: str) -> int:
    """pytest 출력에서 통과한 테스트 수를 파싱한다."""
    match = re.search(r"(\d+) passed", output)
    return int(match.group(1)) if match else 0


def main():
    parser = argparse.ArgumentParser(description="테스트 게이트키퍼")
    parser.add_argument(
        "--gate",
        action="store_true",
        help=f"게이트 모드: {GATE_THRESHOLD}개 이상 통과해야 exit 0",
    )
    args = parser.parse_args()

    returncode, output = run_pytest()
    sys.stdout.buffer.write(output.encode("utf-8", errors="replace"))
    sys.stdout.buffer.flush()

    def _print(msg: str):
        sys.stdout.buffer.write((msg + "\n").encode("utf-8", errors="replace"))
        sys.stdout.buffer.flush()

    if args.gate:
        passed = parse_passed_count(output)
        _print(f"\n[게이트] 통과 테스트: {passed}/{GATE_THRESHOLD} 기준")
        if passed < GATE_THRESHOLD:
            _print(f"[게이트] 실패 - {GATE_THRESHOLD}개 이상 통과 필요")
            sys.exit(1)
        else:
            _print(f"[게이트] 통과 - {passed}개 테스트 성공")
            sys.exit(0)
    else:
        sys.exit(returncode)


if __name__ == "__main__":
    main()
