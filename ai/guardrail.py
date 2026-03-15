"""
AI 생성 전략 코드 보안 검사 모듈.

AST 기반 정적 분석으로 위험 import/호출/속성을 차단하고,
샌드박스 환경에서 런타임 실행을 검증하며, 반환 스키마를 확인한다.
"""
import ast
import builtins
import threading
from dataclasses import dataclass, field

import numpy as np
import pandas as pd


# ─── 차단/허용 목록 ──────────────────────────────────────────────

BLOCKED_MODULES = {
    "os", "subprocess", "shutil", "socket", "sys", "ctypes", "importlib",
    "builtins", "code", "codeop", "runpy", "multiprocessing", "threading",
    "signal", "pickle", "shelve", "marshal", "tempfile", "glob", "pathlib",
    "io", "http", "urllib", "requests", "webbrowser",
}

BLOCKED_CALLS = {
    "eval", "exec", "__import__", "compile", "open",
    "getattr", "setattr", "delattr", "globals", "locals",
    "breakpoint", "exit", "quit",
}

ALLOWED_MODULES = {
    "pandas", "numpy", "math", "statistics", "collections", "functools",
    "itertools", "operator", "decimal", "datetime", "typing", "dataclasses",
    "abc", "enum", "copy", "warnings",
}


# ─── 결과 데이터 클래스 ───────────────────────────────────────────

@dataclass
class Violation:
    """보안 위반 항목."""
    category: str        # "dangerous_import" | "dangerous_call" | "dangerous_attribute"
    description: str
    line_number: int


@dataclass
class GuardrailResult:
    """validate_strategy_code() 반환값."""
    is_safe: bool
    violations: list[Violation] = field(default_factory=list)
    has_generate_signals: bool = False


class GuardrailError(ValueError):
    """가드레일 검증 실패 시 발생하는 예외."""

    def __init__(self, message: str, result: GuardrailResult):
        super().__init__(message)
        self.result = result


# ─── AST 검사 함수 ───────────────────────────────────────────────

def _check_dangerous_imports(tree: ast.AST) -> list[Violation]:
    """ast.Import / ast.ImportFrom 노드에서 차단 모듈을 검사한다."""
    violations = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top in BLOCKED_MODULES:
                    violations.append(Violation(
                        category="dangerous_import",
                        description=f"차단된 모듈 import: {alias.name}",
                        line_number=node.lineno,
                    ))
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            top = module.split(".")[0]
            if top in BLOCKED_MODULES:
                violations.append(Violation(
                    category="dangerous_import",
                    description=f"차단된 모듈 from-import: {module}",
                    line_number=node.lineno,
                ))
    return violations


def _check_dangerous_calls(tree: ast.AST) -> list[Violation]:
    """ast.Call 노드에서 차단 내장 함수 호출을 검사한다."""
    violations = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            # 단순 이름 호출: eval(...), exec(...)
            if isinstance(func, ast.Name) and func.id in BLOCKED_CALLS:
                violations.append(Violation(
                    category="dangerous_call",
                    description=f"차단된 함수 호출: {func.id}()",
                    line_number=node.lineno,
                ))
    return violations


def _check_dangerous_attributes(tree: ast.AST) -> list[Violation]:
    """ast.Attribute 노드에서 차단 속성 접근 패턴을 검사한다."""
    violations = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            # os.system, subprocess.call 등 — 루트 이름이 차단 모듈인 경우
            if isinstance(node.value, ast.Name) and node.value.id in BLOCKED_MODULES:
                violations.append(Violation(
                    category="dangerous_attribute",
                    description=(
                        f"차단된 모듈 속성 접근: {node.value.id}.{node.attr}"
                    ),
                    line_number=node.lineno,
                ))
            # builtins.__import__ 등 — 중첩 속성
            if isinstance(node.value, ast.Attribute):
                parent = node.value
                if (
                    isinstance(parent.value, ast.Name)
                    and parent.value.id in BLOCKED_MODULES
                ):
                    violations.append(Violation(
                        category="dangerous_attribute",
                        description=(
                            f"차단된 중첩 속성 접근: "
                            f"{parent.value.id}.{parent.attr}.{node.attr}"
                        ),
                        line_number=node.lineno,
                    ))
    return violations


def _check_has_generate_signals_ast(tree: ast.AST) -> bool:
    """AST 기반으로 generate_signals 함수 정의 존재 여부를 확인한다."""
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "generate_signals":
            return True
    return False


# ─── 샌드박스 실행 ───────────────────────────────────────────────

def _make_dummy_df(rows: int = 60) -> pd.DataFrame:
    """샌드박스 테스트용 더미 가격 DataFrame을 생성한다."""
    dates = pd.date_range(start="2024-01-02", periods=rows, freq="B")
    prices = [10000 + i * 100 for i in range(rows)]
    return pd.DataFrame({
        "Open":   prices,
        "High":   [p + 50 for p in prices],
        "Low":    [p - 50 for p in prices],
        "Close":  prices,
        "Volume": [100000] * rows,
    }, index=dates)


def _make_safe_import():
    """
    허용 모듈(ALLOWED_MODULES)만 import 가능한 안전한 __import__ 함수를 반환한다.
    """
    _real_import = builtins.__import__

    def _safe_import(name, *args, **kwargs):
        top = name.split(".")[0]
        if top not in ALLOWED_MODULES:
            raise ImportError(
                f"샌드박스에서 허용되지 않는 모듈: {name}. "
                f"허용 모듈: {sorted(ALLOWED_MODULES)}"
            )
        return _real_import(name, *args, **kwargs)

    return _safe_import


def _run_sandbox_test(code: str) -> list[Violation]:
    """
    제한된 글로벌 환경에서 generate_signals를 실행해 런타임 오류와 스키마를 검증한다.

    pandas/numpy만 허용된 샌드박스 globals에서 exec 후 함수를 호출한다.
    Windows 호환을 위해 signal 대신 threading.Timer를 사용한다.
    """
    violations = []
    dummy_df = _make_dummy_df()

    # 샌드박스 globals — 허용 모듈만 import 가능한 안전한 __import__ 포함
    sandbox_globals = {
        "__builtins__": {
            "__import__": _make_safe_import(),
            "__build_class__": __build_class__,
            "len": len, "range": range, "enumerate": enumerate,
            "zip": zip, "map": map, "filter": filter, "sorted": sorted,
            "list": list, "dict": dict, "set": set, "tuple": tuple,
            "int": int, "float": float, "str": str, "bool": bool,
            "abs": abs, "min": min, "max": max, "sum": sum,
            "round": round, "print": print, "isinstance": isinstance,
            "type": type, "None": None, "True": True, "False": False,
            "hasattr": hasattr, "getattr": getattr,
        },
        "__name__": "__sandbox__",
        "pd": pd,
        "pandas": pd,
        "np": np,
        "numpy": np,
    }

    # 타임아웃 플래그
    timed_out = [False]
    result_holder = [None]
    error_holder = [None]

    def _run():
        try:
            # globals만 사용해야 import된 모듈이 함수 스코프에서도 접근 가능
            exec(code, sandbox_globals)  # noqa: S102
            func = sandbox_globals.get("generate_signals")
            if func is None:
                return
            result_holder[0] = func(dummy_df)
        except Exception as exc:  # noqa: BLE001
            error_holder[0] = exc

    timer = threading.Timer(10.0, lambda: timed_out.__setitem__(0, True))
    t = threading.Thread(target=_run, daemon=True)
    timer.start()
    t.start()
    t.join(timeout=10.5)
    timer.cancel()

    if timed_out[0] or t.is_alive():
        violations.append(Violation(
            category="sandbox_timeout",
            description="generate_signals 실행이 10초를 초과했습니다.",
            line_number=0,
        ))
        return violations

    if error_holder[0] is not None:
        exc = error_holder[0]
        violations.append(Violation(
            category="sandbox_runtime_error",
            description=f"런타임 오류: {type(exc).__name__}: {exc}",
            line_number=0,
        ))
        return violations

    # 스키마 검증
    result = result_holder[0]
    if result is None:
        return violations  # generate_signals 없으면 AST 단계에서 이미 처리됨

    if not isinstance(result, pd.Series):
        violations.append(Violation(
            category="schema_error",
            description=(
                f"generate_signals 반환값이 pd.Series가 아닙니다: "
                f"{type(result).__name__}"
            ),
            line_number=0,
        ))
        return violations

    if len(result) != len(dummy_df):
        violations.append(Violation(
            category="schema_error",
            description=(
                f"반환 Series 길이 불일치: "
                f"기대 {len(dummy_df)}, 실제 {len(result)}"
            ),
            line_number=0,
        ))

    valid_values = {-1, 0, 1}
    actual_values = set(result.dropna().unique())
    if not actual_values.issubset(valid_values):
        invalid = actual_values - valid_values
        violations.append(Violation(
            category="schema_error",
            description=f"허용되지 않은 시그널 값: {invalid} (허용: {{-1, 0, 1}})",
            line_number=0,
        ))

    return violations


# ─── 통합 진입점 ─────────────────────────────────────────────────

def validate_strategy_code(code: str) -> GuardrailResult:
    """
    AI 생성 전략 코드를 통합 검증한다.

    순서:
    1. AST 파싱 (문법 오류 → 즉시 실패)
    2. 위험 import 검사
    3. 위험 호출 검사
    4. 위험 속성 검사
    5. generate_signals 함수 정의 AST 확인
    6. (is_safe인 경우) 샌드박스 실행 + 스키마 검증

    Args:
        code: 검사할 Python 코드 문자열

    Returns:
        GuardrailResult (is_safe, violations, has_generate_signals)
    """
    # 빈 코드 처리
    if not code or not code.strip():
        return GuardrailResult(
            is_safe=False,
            violations=[Violation(
                category="empty_code",
                description="코드가 비어 있습니다.",
                line_number=0,
            )],
            has_generate_signals=False,
        )

    # AST 파싱
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return GuardrailResult(
            is_safe=False,
            violations=[Violation(
                category="syntax_error",
                description=f"문법 오류: {exc}",
                line_number=exc.lineno or 0,
            )],
            has_generate_signals=False,
        )

    violations: list[Violation] = []
    violations.extend(_check_dangerous_imports(tree))
    violations.extend(_check_dangerous_calls(tree))
    violations.extend(_check_dangerous_attributes(tree))

    has_generate_signals = _check_has_generate_signals_ast(tree)
    if not has_generate_signals:
        violations.append(Violation(
            category="missing_interface",
            description="generate_signals 함수 정의가 없습니다.",
            line_number=0,
        ))

    # 정적 분석 위반이 있으면 샌드박스 건너뜀
    if violations:
        return GuardrailResult(
            is_safe=False,
            violations=violations,
            has_generate_signals=has_generate_signals,
        )

    # 샌드박스 + 스키마 검증
    sandbox_violations = _run_sandbox_test(code)
    violations.extend(sandbox_violations)

    return GuardrailResult(
        is_safe=len(violations) == 0,
        violations=violations,
        has_generate_signals=has_generate_signals,
    )
