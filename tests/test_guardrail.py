"""
ai/guardrail.py AST 기반 보안 검사 단위 테스트.
위험 import/호출/속성 차단과 안전 코드 허용을 검증한다.
"""
import pytest
from ai.guardrail import (
    GuardrailResult,
    Violation,
    _check_dangerous_attributes,
    _check_dangerous_calls,
    _check_dangerous_imports,
    _check_has_generate_signals_ast,
    validate_strategy_code,
)
import ast


# ─── 헬퍼 ────────────────────────────────────────────────────────

def _parse(code: str):
    return ast.parse(code)


def _has_violation(violations: list[Violation], category: str) -> bool:
    return any(v.category == category for v in violations)


# ─── 위험 import 차단 (7개) ───────────────────────────────────────

class TestDangerousImports:

    def test_import_os_차단(self):
        code = "import os\n\ndef generate_signals(df): return None"
        result = validate_strategy_code(code)
        assert not result.is_safe
        assert any("os" in v.description for v in result.violations)

    def test_import_subprocess_차단(self):
        code = "import subprocess\n\ndef generate_signals(df): return None"
        result = validate_strategy_code(code)
        assert not result.is_safe
        assert any("subprocess" in v.description for v in result.violations)

    def test_from_os_import_system_차단(self):
        code = "from os import system\n\ndef generate_signals(df): return None"
        result = validate_strategy_code(code)
        assert not result.is_safe

    def test_import_shutil_차단(self):
        code = "import shutil\n\ndef generate_signals(df): return None"
        result = validate_strategy_code(code)
        assert not result.is_safe

    def test_import_socket_차단(self):
        code = "import socket\n\ndef generate_signals(df): return None"
        result = validate_strategy_code(code)
        assert not result.is_safe

    def test_import_ctypes_차단(self):
        code = "import ctypes\n\ndef generate_signals(df): return None"
        result = validate_strategy_code(code)
        assert not result.is_safe

    def test_import_importlib_차단(self):
        code = "import importlib\n\ndef generate_signals(df): return None"
        result = validate_strategy_code(code)
        assert not result.is_safe


# ─── 위험 호출 차단 (5개) ─────────────────────────────────────────

class TestDangerousCalls:

    def test_eval_호출_차단(self):
        code = "import pandas as pd\n\ndef generate_signals(df):\n    eval('1+1')\n    return pd.Series(0, index=df.index)"
        result = validate_strategy_code(code)
        assert not result.is_safe
        assert any("eval" in v.description for v in result.violations)

    def test_exec_호출_차단(self):
        code = "import pandas as pd\n\ndef generate_signals(df):\n    exec('x=1')\n    return pd.Series(0, index=df.index)"
        result = validate_strategy_code(code)
        assert not result.is_safe

    def test_dunder_import_차단(self):
        code = "import pandas as pd\n\ndef generate_signals(df):\n    __import__('os')\n    return pd.Series(0, index=df.index)"
        result = validate_strategy_code(code)
        assert not result.is_safe

    def test_open_차단(self):
        code = "import pandas as pd\n\ndef generate_signals(df):\n    open('/etc/passwd')\n    return pd.Series(0, index=df.index)"
        result = validate_strategy_code(code)
        assert not result.is_safe

    def test_compile_차단(self):
        code = "import pandas as pd\n\ndef generate_signals(df):\n    compile('x=1', '<s>', 'exec')\n    return pd.Series(0, index=df.index)"
        result = validate_strategy_code(code)
        assert not result.is_safe


# ─── 위험 속성 차단 (2개) ─────────────────────────────────────────

class TestDangerousAttributes:

    def test_os_system_패턴_차단(self):
        code = "import pandas as pd\n\ndef generate_signals(df):\n    os.system('ls')\n    return pd.Series(0, index=df.index)"
        tree = _parse(code)
        violations = _check_dangerous_attributes(tree)
        assert len(violations) > 0
        assert any("os" in v.description for v in violations)

    def test_builtins_dunder_import_패턴_차단(self):
        # builtins.__import__ 중첩 속성 패턴
        code = "x = builtins.__import__"
        tree = _parse(code)
        violations = _check_dangerous_attributes(tree)
        assert len(violations) > 0


# ─── 안전 코드 통과 (3개) ─────────────────────────────────────────

class TestSafeCode:

    def test_pandas_numpy만_사용하는_전략_통과(self, dummy_strategy_code):
        result = validate_strategy_code(dummy_strategy_code)
        assert result.is_safe, f"위반: {result.violations}"

    def test_math_statistics_허용(self):
        code = """import pandas as pd
import math
import statistics

def generate_signals(df):
    mean = statistics.mean([1, 2, 3])
    return pd.Series(0, index=df.index, dtype=int)
"""
        result = validate_strategy_code(code)
        assert result.is_safe, f"위반: {result.violations}"

    def test_strategy_default_통과(self):
        """strategies/strategy_default.py 코드가 가드레일을 통과해야 한다."""
        from pathlib import Path
        default_path = Path("strategies/strategy_default.py")
        if not default_path.exists():
            pytest.skip("strategy_default.py 파일 없음")
        code = default_path.read_text(encoding="utf-8")
        # 헤더 독스트링 제거 후 실제 코드 부분만 추출
        result = validate_strategy_code(code)
        assert result.is_safe, f"위반: {result.violations}"


# ─── AST 인터페이스 확인 (2개) ────────────────────────────────────

class TestGenerateSignalsCheck:

    def test_generate_signals_존재(self):
        code = "def generate_signals(df):\n    pass"
        tree = _parse(code)
        assert _check_has_generate_signals_ast(tree) is True

    def test_generate_signals_부재(self):
        code = "def other_function(df):\n    pass"
        tree = _parse(code)
        assert _check_has_generate_signals_ast(tree) is False


# ─── 엣지 케이스 (4개) ───────────────────────────────────────────

class TestEdgeCases:

    def test_문자열_내_import_os는_무시(self):
        """코드 내 문자열 리터럴 'import os'는 차단하지 않는다."""
        code = """import pandas as pd

def generate_signals(df):
    comment = "import os is dangerous"
    return pd.Series(0, index=df.index, dtype=int)
"""
        result = validate_strategy_code(code)
        assert result.is_safe, f"문자열 내 import가 잘못 차단됨: {result.violations}"

    def test_주석_내_import는_무시(self):
        """# import os 형태의 주석은 AST에 포함되지 않으므로 차단하지 않는다."""
        code = """import pandas as pd
# import os  -- 이건 주석입니다

def generate_signals(df):
    return pd.Series(0, index=df.index, dtype=int)
"""
        result = validate_strategy_code(code)
        assert result.is_safe, f"주석 내 import가 잘못 차단됨: {result.violations}"

    def test_복수_위반_모두_보고(self):
        """여러 위반이 있을 때 모두 violations 목록에 포함되어야 한다."""
        code = "import os\nimport subprocess\n\ndef generate_signals(df): pass"
        result = validate_strategy_code(code)
        assert not result.is_safe
        assert len(result.violations) >= 2

    def test_빈_코드(self):
        """빈 코드는 is_safe=False를 반환해야 한다."""
        result = validate_strategy_code("")
        assert not result.is_safe
        result2 = validate_strategy_code("   \n  ")
        assert not result2.is_safe
