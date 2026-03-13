"""
종목별 전략 파일을 런타임에 동적으로 로드하는 모듈.

importlib를 사용하여 strategies/strategy_{code}.py를 동적으로 임포트한다.
전략 파일이 없거나 로딩에 실패하면 기본 전략(strategy_default.py)으로 폴백한다.
"""
import importlib.util
import sys
from pathlib import Path
from typing import Callable

import pandas as pd


# 기본 전략 경로 (폴백용)
DEFAULT_STRATEGY_PATH = Path("strategies/strategy_default.py")
STRATEGIES_DIR = Path("strategies")


def load_strategy(code: str) -> Callable[[pd.DataFrame], pd.Series]:
    """
    종목 코드에 해당하는 전략 파일을 동적으로 로드한다.

    로딩 우선순위:
    1. strategies/strategy_{code}.py (종목별 AI 생성 전략)
    2. strategies/strategy_default.py (기본 이동평균 교차 전략, 폴백)

    Args:
        code: 종목 코드 (6자리 숫자)

    Returns:
        generate_signals 함수 (df: pd.DataFrame) -> pd.Series

    Note:
        - 종목별 전략 파일 로딩 실패 시 기본 전략을 사용하고 경고 메시지를 출력한다.
        - 기본 전략 로딩도 실패하면 RuntimeError를 발생시킨다.
    """
    strategy_path = STRATEGIES_DIR / f"strategy_{code}.py"

    # 1차 시도: 종목별 전략 파일
    if strategy_path.exists():
        try:
            generate_signals = _load_module_function(
                str(strategy_path),
                module_name=f"strategy_{code}",
                function_name="generate_signals",
            )
            return generate_signals
        except Exception as e:
            print(
                f"  [경고] strategy_{code}.py 로딩 실패: {e}\n"
                f"  기본 전략(strategy_default.py)으로 폴백합니다."
            )

    # 2차 시도: 기본 전략 폴백
    if DEFAULT_STRATEGY_PATH.exists():
        try:
            generate_signals = _load_module_function(
                str(DEFAULT_STRATEGY_PATH),
                module_name="strategy_default",
                function_name="generate_signals",
            )
            return generate_signals
        except Exception as e:
            raise RuntimeError(
                f"기본 전략(strategy_default.py) 로딩도 실패했습니다: {e}"
            )

    raise RuntimeError(
        f"전략 파일을 찾을 수 없습니다: {strategy_path}, {DEFAULT_STRATEGY_PATH}"
    )


def _load_module_function(
    file_path: str,
    module_name: str,
    function_name: str,
) -> Callable:
    """
    Python 파일에서 특정 함수를 동적으로 로드한다.

    Args:
        file_path: Python 파일 경로
        module_name: 모듈에 부여할 이름 (sys.modules 등록용)
        function_name: 로드할 함수 이름

    Returns:
        로드된 함수 객체

    Raises:
        ImportError: 파일 로딩 실패 시
        AttributeError: 함수가 존재하지 않을 때
    """
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"모듈 스펙 생성 실패: {file_path}")

    module = importlib.util.module_from_spec(spec)

    # 기존 모듈 캐시 제거 (재로딩 시 최신 파일 반영)
    if module_name in sys.modules:
        del sys.modules[module_name]

    sys.modules[module_name] = module
    spec.loader.exec_module(module)

    if not hasattr(module, function_name):
        raise AttributeError(
            f"{file_path}에 {function_name} 함수가 없습니다."
        )

    return getattr(module, function_name)


if __name__ == "__main__":
    import numpy as np

    generate_fn = load_strategy("005930")  # AI 전략 없으면 기본 전략으로 폴백
    print(f"로드된 전략 함수: {generate_fn.__module__}.{generate_fn.__name__}")

    # 로드된 함수로 시그널 생성 테스트
    dates = pd.date_range("2024-01-01", periods=60, freq="B")
    prices = np.linspace(70000, 80000, 60)
    df_test = pd.DataFrame({
        "Close": prices,
        "Open": prices,
        "High": prices * 1.01,
        "Low": prices * 0.99,
        "Volume": [1_000_000] * 60,
    }, index=dates)

    signals = generate_fn(df_test)
    assert len(signals) == len(df_test), "시그널 길이 불일치"
    assert set(signals.unique()).issubset({-1, 0, 1}), "시그널 값 범위 오류"
    print("동적 전략 임포터 검증 통과")
