"""
전체 파이프라인 통합 테스트.
AI 생성 전략 코드가 guardrail → save → load → backtest 흐름에서
올바르게 동작하는지 검증한다.
"""
import time
import pytest
from pathlib import Path
from ai.guardrail import GuardrailError, validate_strategy_code
from ai.strategy_generator import StrategyGenerator
from engine.backtester import Backtester


# ─── 테스트용 전략 코드 상수 ─────────────────────────────────────

VALID_PIPELINE_CODE = """import pandas as pd

def generate_signals(df):
    signals = pd.Series(0, index=df.index, dtype=int)
    signals.iloc[0] = 1
    signals.iloc[-1] = -1
    return signals
"""

DANGEROUS_PIPELINE_CODE = """import os
import pandas as pd

def generate_signals(df):
    os.system("echo pwned")
    return pd.Series(0, index=df.index, dtype=int)
"""

RUNTIME_ERROR_CODE = """import pandas as pd

def generate_signals(df):
    raise RuntimeError("런타임 오류 발생")
    return pd.Series(0, index=df.index, dtype=int)
"""

SCHEMA_MISMATCH_CODE = """import pandas as pd

def generate_signals(df):
    return pd.Series([999, 999, 999])
"""


# ─── 통합 테스트 ─────────────────────────────────────────────────

class TestPipelineIntegration:

    @pytest.fixture
    def generator(self, tmp_path):
        return StrategyGenerator(strategies_dir=str(tmp_path / "strategies"))

    def test_정상_흐름(self, generator, sample_price_df):
        """정상 전략이 가드레일 → 저장 → 백테스팅 전체 파이프라인을 통과해야 한다."""
        # guardrail 단독 검증
        result = validate_strategy_code(VALID_PIPELINE_CODE)
        assert result.is_safe

        # 저장
        saved = generator.save_strategy("005930", VALID_PIPELINE_CODE)
        assert saved.exists()

        # 로드 후 백테스팅
        import importlib.util
        spec = importlib.util.spec_from_file_location("strategy_005930", saved)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        backtester = Backtester(initial_capital=1_000_000)
        report = backtester.run(sample_price_df, mod.generate_signals)
        assert report is not None

    def test_위험_코드_파이프라인_차단(self, generator):
        """os.system을 포함한 코드는 저장 단계에서 차단되어야 한다."""
        with pytest.raises((GuardrailError, ValueError)):
            generator.save_strategy("005930", DANGEROUS_PIPELINE_CODE)

    def test_런타임_오류_샌드박스_차단(self, generator):
        """런타임에 예외를 발생시키는 코드는 저장되지 않아야 한다."""
        with pytest.raises((GuardrailError, ValueError)):
            generator.save_strategy("005930", RUNTIME_ERROR_CODE)

    def test_스키마_불일치_차단(self, generator):
        """잘못된 스키마를 반환하는 코드는 저장되지 않아야 한다."""
        with pytest.raises((GuardrailError, ValueError)):
            generator.save_strategy("005930", SCHEMA_MISMATCH_CODE)

    def test_파이프라인_1분_이내_완료(self, generator):
        """전체 guardrail 검증이 60초 이내에 완료되어야 한다."""
        start = time.time()
        result = validate_strategy_code(VALID_PIPELINE_CODE)
        elapsed = time.time() - start
        assert result.is_safe
        assert elapsed < 60, f"guardrail 검증이 너무 오래 걸림: {elapsed:.1f}초"
