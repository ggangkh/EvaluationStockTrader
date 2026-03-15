"""
AI가 생성한 전략 코드를 파일로 저장하는 전략 코드 생성기.

생성된 코드의 문법을 compile()로 사전 검증하며,
이전 전략은 strategies/history/ 디렉토리에 버전 이력으로 보존한다.
"""
import shutil
from pathlib import Path

from ai.guardrail import GuardrailError, validate_strategy_code


# 전략 파일 저장 경로 상수
STRATEGIES_DIR = Path("strategies")
HISTORY_DIR = STRATEGIES_DIR / "history"

# AI 생성 전략 파일 헤더 (인터페이스 명시)
_FILE_HEADER = '''"""
종목 코드 {code} 자동 생성 전략 (세대 {generation}).

이 파일은 AI(Claude)가 자동 생성한 코드입니다.
수동 편집 시 다음 진화 세대에서 덮어쓸 수 있습니다.

인터페이스:
    generate_signals(df: pd.DataFrame) -> pd.Series
    - 반환값: 1=매수, -1=매도, 0=홀드
"""
'''


def validate_code_syntax(code: str) -> bool:
    """
    Python 코드의 문법을 compile()로 사전 검증한다.

    Args:
        code: 검증할 Python 코드 문자열

    Returns:
        True이면 문법 정상, False이면 문법 오류

    Note:
        compile()은 문법만 검증하며, 런타임 오류(NameError 등)는 검출 불가.
    """
    try:
        compile(code, "<string>", "exec")
        return True
    except SyntaxError:
        return False


def _check_has_generate_signals(code: str) -> bool:
    """
    코드에 generate_signals 함수 정의가 있는지 확인한다.

    Args:
        code: 검사할 Python 코드 문자열

    Returns:
        True이면 함수 정의 존재, False이면 없음
    """
    return "def generate_signals" in code


def save_strategy(
    code: str,
    strategy_code: str,
    generation: int,
) -> Path:
    """
    AI가 생성한 전략 코드를 strategies/strategy_{code}.py로 저장한다.

    저장 전 다음 순서로 처리한다:
    1. 코드 문법 검증 (compile())
    2. generate_signals 함수 정의 확인
    3. 기존 전략 파일이 있으면 history/에 버전 이력으로 백업
    4. 새 전략 파일 저장

    Args:
        code: 종목 코드 (6자리 숫자)
        strategy_code: AI가 생성한 Python 코드 문자열
        generation: 현재 진화 세대 번호 (1부터 시작)

    Returns:
        저장된 전략 파일 경로 (Path 객체)

    Raises:
        ValueError: 코드 문법 오류가 있는 경우
        ValueError: generate_signals 함수가 없는 경우
    """
    # 1. 문법 검증 (빠른 실패)
    if not validate_code_syntax(strategy_code):
        raise ValueError(
            f"종목 {code} 세대 {generation} 전략 코드에 문법 오류가 있습니다."
        )

    # 2. AST 보안 검사 + 샌드박스 + 스키마 검증
    result = validate_strategy_code(strategy_code)
    if not result.is_safe:
        descriptions = "; ".join(v.description for v in result.violations)
        raise GuardrailError(
            f"종목 {code} 세대 {generation} 전략 코드가 가드레일 검증에 실패했습니다: "
            f"{descriptions}",
            result=result,
        )

    # 3. 디렉토리 생성
    STRATEGIES_DIR.mkdir(exist_ok=True)
    HISTORY_DIR.mkdir(exist_ok=True)

    target_path = STRATEGIES_DIR / f"strategy_{code}.py"

    # 4. 기존 파일 버전 이력으로 백업
    if target_path.exists():
        version = generation - 1  # 현재 파일은 이전 세대 버전
        history_path = HISTORY_DIR / f"strategy_{code}_v{version}.py"
        shutil.copy2(target_path, history_path)

    # 5. 새 전략 파일 저장 (헤더 + 코드)
    header = _FILE_HEADER.format(code=code, generation=generation)
    full_content = header + "\n" + strategy_code

    target_path.write_text(full_content, encoding="utf-8")
    return target_path


def get_latest_version(code: str) -> int:
    """
    특정 종목의 현재까지 저장된 최신 버전 번호를 반환한다.

    Args:
        code: 종목 코드 (6자리 숫자)

    Returns:
        최신 버전 번호 (0이면 이력 없음)
    """
    if not HISTORY_DIR.exists():
        return 0

    pattern = f"strategy_{code}_v*.py"
    history_files = list(HISTORY_DIR.glob(pattern))

    if not history_files:
        return 0

    versions = []
    for f in history_files:
        stem = f.stem  # "strategy_005930_v2"
        try:
            version = int(stem.split("_v")[-1])
            versions.append(version)
        except (ValueError, IndexError):
            continue

    return max(versions) if versions else 0


class StrategyGenerator:
    """
    전략 코드 저장/관리 클래스.

    save_strategy 모듈 함수의 객체지향 래퍼.
    strategies_dir 파라미터로 저장 경로를 커스텀할 수 있어 테스트에 유용하다.
    """

    def __init__(self, strategies_dir: str = "strategies"):
        """
        Args:
            strategies_dir: 전략 파일을 저장할 디렉토리 경로
        """
        self._strategies_dir = Path(strategies_dir)
        self._history_dir = self._strategies_dir / "history"
        self._generation_counter: dict = {}  # code -> current generation

    def save_strategy(self, code: str, strategy_code: str, generation: int = None) -> Path:
        """
        AI가 생성한 전략 코드를 strategy_{code}.py로 저장한다.

        Args:
            code: 종목 코드 (6자리 숫자)
            strategy_code: 저장할 Python 코드 문자열
            generation: 세대 번호 (None이면 자동 증가)

        Returns:
            저장된 전략 파일 경로

        Raises:
            SyntaxError/ValueError: 코드 문법 오류 또는 인터페이스 미구현
        """
        # generation 자동 증가
        if generation is None:
            self._generation_counter[code] = self._generation_counter.get(code, 0) + 1
            generation = self._generation_counter[code]

        # 1. 문법 검증 (빠른 실패)
        if not validate_code_syntax(strategy_code):
            raise ValueError(
                f"종목 {code} 세대 {generation} 전략 코드에 문법 오류가 있습니다."
            )

        # 2. AST 보안 검사 + 샌드박스 + 스키마 검증
        result = validate_strategy_code(strategy_code)
        if not result.is_safe:
            descriptions = "; ".join(v.description for v in result.violations)
            raise GuardrailError(
                f"종목 {code} 세대 {generation} 전략 코드가 가드레일 검증에 실패했습니다: "
                f"{descriptions}",
                result=result,
            )

        # 3. 디렉토리 생성
        self._strategies_dir.mkdir(parents=True, exist_ok=True)
        self._history_dir.mkdir(parents=True, exist_ok=True)

        target_path = self._strategies_dir / f"strategy_{code}.py"

        # 4. 기존 파일 버전 이력으로 백업
        if target_path.exists():
            version = generation - 1
            history_path = self._history_dir / f"strategy_{code}_v{version}.py"
            shutil.copy2(target_path, history_path)

        # 5. 새 전략 파일 저장
        header = _FILE_HEADER.format(code=code, generation=generation)
        full_content = header + "\n" + strategy_code
        target_path.write_text(full_content, encoding="utf-8")
        return target_path


if __name__ == "__main__":
    # 단위 검증
    valid_code = """
import pandas as pd


def generate_signals(df: pd.DataFrame) -> pd.Series:
    \"\"\"단순 매수 전략 (테스트용).\"\"\"
    return pd.Series(0, index=df.index, dtype=int)
"""

    invalid_syntax = "def generate_signals(df: this is not valid python"
    no_interface = "import pandas as pd\nx = 1"

    # 문법 검증 테스트
    assert validate_code_syntax(valid_code) is True, "유효한 코드가 실패로 판정됨"
    assert validate_code_syntax(invalid_syntax) is False, "무효한 코드가 성공으로 판정됨"
    assert _check_has_generate_signals(valid_code) is True
    assert _check_has_generate_signals(no_interface) is False
    print("코드 검증 로직 테스트 통과")

    # 파일 저장 테스트
    test_path = save_strategy("999999", valid_code, generation=1)
    assert test_path.exists(), "전략 파일이 생성되지 않았습니다"
    assert "generate_signals" in test_path.read_text(encoding="utf-8")
    print(f"전략 파일 저장 테스트 통과: {test_path}")

    # 2세대 저장 -> 1세대 이력 확인
    save_strategy("999999", valid_code, generation=2)
    history_file = HISTORY_DIR / "strategy_999999_v1.py"
    assert history_file.exists(), "이력 파일이 생성되지 않았습니다"
    print(f"버전 이력 저장 테스트 통과: {history_file}")

    # 테스트 파일 정리
    test_path.unlink(missing_ok=True)
    history_file.unlink(missing_ok=True)
    print("전략 코드 생성기 검증 통과")
