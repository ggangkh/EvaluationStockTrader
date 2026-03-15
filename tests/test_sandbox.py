"""
ai/guardrail.py 샌드박스 실행 및 스키마 검증 테스트.
런타임 오류 포착, 반환값 타입/길이/범위 검증을 확인한다.
"""
import pandas as pd
import numpy as np
import pytest
from ai.guardrail import _run_sandbox_test, validate_strategy_code


# ─── 런타임 오류 포착 (4개) ───────────────────────────────────────

class TestRuntimeErrors:

    def test_ZeroDivisionError_포착(self):
        code = """import pandas as pd

def generate_signals(df):
    x = 1 / 0
    return pd.Series(0, index=df.index, dtype=int)
"""
        violations = _run_sandbox_test(code)
        assert any("ZeroDivisionError" in v.description for v in violations)

    def test_TypeError_포착(self):
        code = """import pandas as pd

def generate_signals(df):
    result = "string" + 1
    return pd.Series(0, index=df.index, dtype=int)
"""
        violations = _run_sandbox_test(code)
        assert any("TypeError" in v.description for v in violations)

    def test_IndexError_포착(self):
        code = """import pandas as pd

def generate_signals(df):
    lst = []
    _ = lst[100]
    return pd.Series(0, index=df.index, dtype=int)
"""
        violations = _run_sandbox_test(code)
        assert any("IndexError" in v.description for v in violations)

    def test_정상_전략_통과(self, dummy_strategy_code):
        violations = _run_sandbox_test(dummy_strategy_code)
        # 런타임 오류나 스키마 오류가 없어야 함
        runtime_errors = [
            v for v in violations
            if v.category in ("sandbox_runtime_error", "schema_error", "sandbox_timeout")
        ]
        assert len(runtime_errors) == 0, f"정상 전략이 실패: {runtime_errors}"


# ─── 스키마 검증 (5개) ───────────────────────────────────────────

class TestSchemaValidation:

    def test_반환값_타입_검증_실패(self):
        """dict를 반환하면 schema_error 위반이 발생해야 한다."""
        code = """def generate_signals(df):
    return {}
"""
        violations = _run_sandbox_test(code)
        assert any(v.category == "schema_error" for v in violations)

    def test_반환값_타입_검증_실패_정수(self):
        """정수를 반환하면 schema_error 위반이 발생해야 한다."""
        code = """def generate_signals(df):
    return 42
"""
        violations = _run_sandbox_test(code)
        assert any(v.category == "schema_error" for v in violations)

    def test_길이_불일치(self):
        """df보다 짧은 Series를 반환하면 schema_error가 발생해야 한다."""
        code = """import pandas as pd

def generate_signals(df):
    return pd.Series([0, 1, -1])  # 길이 3, df는 60
"""
        violations = _run_sandbox_test(code)
        assert any(
            v.category == "schema_error" and "길이" in v.description
            for v in violations
        )

    def test_시그널_범위_벗어남(self):
        """시그널 값에 2가 포함되면 schema_error가 발생해야 한다."""
        code = """import pandas as pd

def generate_signals(df):
    signals = pd.Series(2, index=df.index, dtype=int)
    return signals
"""
        violations = _run_sandbox_test(code)
        assert any(
            v.category == "schema_error" and "시그널" in v.description
            for v in violations
        )

    def test_정상_통과(self):
        """올바른 시그널 Series를 반환하면 위반이 없어야 한다."""
        code = """import pandas as pd

def generate_signals(df):
    return pd.Series(0, index=df.index, dtype=int)
"""
        violations = _run_sandbox_test(code)
        assert len(violations) == 0, f"정상 코드가 실패: {violations}"

    def test_NaN_포함(self):
        """NaN이 포함된 Series는 dropna 후 검증하므로 통과해야 한다."""
        code = """import pandas as pd
import numpy as np

def generate_signals(df):
    signals = pd.Series(0.0, index=df.index)
    signals.iloc[0] = float('nan')
    return signals
"""
        violations = _run_sandbox_test(code)
        # NaN은 dropna로 제거되므로 스키마 오류가 발생하지 않아야 함
        schema_errors = [v for v in violations if v.category == "schema_error"]
        assert len(schema_errors) == 0, f"NaN 포함 전략이 스키마 오류로 실패: {schema_errors}"


# ─── 통합 (1개) ──────────────────────────────────────────────────

class TestSandboxIntegration:

    def test_AST_통과_런타임_실패(self):
        """AST 검사를 통과하지만 런타임에 실패하는 케이스."""
        code = """import pandas as pd

def generate_signals(df):
    # AST 상으로는 문제없지만 런타임에 NameError 발생
    return undefined_variable
"""
        result = validate_strategy_code(code)
        assert not result.is_safe
        assert any(
            v.category == "sandbox_runtime_error"
            for v in result.violations
        )
