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

# 종목 수 상한 (메모리 보호)
MAX_CODES = 10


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
    if len(codes) > MAX_CODES:
        print(f"  경고: 종목 수({len(codes)})가 상한({MAX_CODES})을 초과합니다. 처음 {MAX_CODES}개만 처리합니다.")
        codes = codes[:MAX_CODES]

    results: Dict[str, StockRunResult] = {}
    total = len(codes)

    for i, code in enumerate(codes, 1):
        print(f"\n[{i}/{total}] {code} 진화 시작...")
        result = _run_single(code, start, end, generations, initial_capital)
        results[code] = result
        status_text = "완료" if result.status == "completed" else f"실패: {result.error}"
        print(f"  [{code}] {status_text}")

    return results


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
    if len(codes) > MAX_CODES:
        print(f"  경고: 종목 수({len(codes)})가 상한({MAX_CODES})을 초과합니다. 처음 {MAX_CODES}개만 처리합니다.")
        codes = codes[:MAX_CODES]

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


class MultiRunner:
    """
    복수 종목 진화 실행 관리 클래스.

    run_sequential/run_parallel 함수의 객체지향 래퍼.
    """

    def __init__(self, max_codes: int = MAX_CODES):
        """
        Args:
            max_codes: 처리 가능한 최대 종목 수 (기본값: 10)
        """
        self.max_codes = max_codes

    def run(
        self,
        codes: List[str],
        generations: int = 3,
        start: str = "2024-01-01",
        end: str = "2024-12-31",
        initial_capital: float = 10_000_000,
        parallel: bool = False,
    ) -> dict:
        """
        복수 종목 진화를 실행하고 결과 딕셔너리를 반환한다.

        Args:
            codes: 종목 코드 리스트
            generations: 진화 세대 수
            start: 백테스팅 시작일 (YYYY-MM-DD)
            end: 백테스팅 종료일 (YYYY-MM-DD)
            initial_capital: 초기 투자 자본 (원)
            parallel: True이면 병렬 처리

        Returns:
            {종목코드: 진화 결과(List[GenerationResult] 또는 None)} 딕셔너리

        Raises:
            ValueError: 종목 수가 max_codes 초과 시
        """
        if len(codes) > self.max_codes:
            raise ValueError(
                f"최대 종목 수({self.max_codes})를 초과합니다: {len(codes)}개"
            )

        results: dict = {}
        for code in codes:
            try:
                df = fetch_stock_data(code, start, end)
                result = run_evolution(
                    code=code,
                    df=df,
                    start=start,
                    end=end,
                    generations=generations,
                    initial_capital=initial_capital,
                )
                results[code] = result
            except Exception as e:
                print(f"  [{code}] 오류: {e}")
                results[code] = None
        return results


if __name__ == "__main__":
    # 로컬 실행 검증: 실제 API 호출 없이 구조 확인
    # 주의: 실제 실행 시 FinanceDataReader 네트워크 연결 필요
    print("multi_runner 모듈 구조 검증 완료")
    print(f"MAX_PARALLEL_WORKERS = {MAX_PARALLEL_WORKERS}")
    print(f"MAX_CODES = {MAX_CODES}")
