"""
전략 생성기(ai/strategy_generator.py) 단위 테스트.
실제 Claude API 호출 없이 파일 저장/로드/폴백 로직만 검증한다.
"""
import pytest
from pathlib import Path
from ai.strategy_generator import StrategyGenerator


VALID_STRATEGY_CODE = '''
import pandas as pd

def generate_signals(df: pd.DataFrame) -> pd.Series:
    """테스트용 더미 전략."""
    signals = pd.Series(0, index=df.index)
    signals.iloc[0] = 1
    signals.iloc[-1] = -1
    return signals
'''

INVALID_SYNTAX_CODE = '''
def generate_signals(df)
    return None  # SyntaxError: 콜론 누락
'''


class TestStrategyGenerator:
    """전략 생성기 파일 저장/검증 테스트."""

    @pytest.fixture
    def temp_strategies_dir(self, tmp_path):
        """임시 strategies 디렉토리 fixture."""
        strategies_dir = tmp_path / "strategies"
        strategies_dir.mkdir()
        (strategies_dir / "history").mkdir()
        return strategies_dir

    @pytest.fixture
    def generator(self, temp_strategies_dir):
        """임시 디렉토리를 사용하는 StrategyGenerator fixture."""
        return StrategyGenerator(strategies_dir=str(temp_strategies_dir))

    def test_유효한_코드_파일_저장(self, generator, temp_strategies_dir):
        """유효한 코드를 strategy_{code}.py로 저장해야 한다."""
        generator.save_strategy("005930", VALID_STRATEGY_CODE)

        saved_file = temp_strategies_dir / "strategy_005930.py"
        assert saved_file.exists(), "전략 파일이 생성되지 않았음"

    def test_저장된_파일_내용_일치(self, generator, temp_strategies_dir):
        """저장된 파일 내용이 원본 코드를 포함해야 한다."""
        generator.save_strategy("005930", VALID_STRATEGY_CODE)

        saved_file = temp_strategies_dir / "strategy_005930.py"
        content = saved_file.read_text(encoding="utf-8")
        assert "generate_signals" in content

    def test_문법_오류_코드_거부(self, generator):
        """문법 오류가 있는 코드는 저장하지 않고 예외를 발생시켜야 한다."""
        with pytest.raises((SyntaxError, ValueError)):
            generator.save_strategy("005930", INVALID_SYNTAX_CODE)

    def test_이력_파일_생성(self, generator, temp_strategies_dir):
        """기존 전략이 있을 때 새 전략 저장 시 이력 파일을 생성해야 한다."""
        # 첫 번째 저장
        generator.save_strategy("005930", VALID_STRATEGY_CODE)
        # 두 번째 저장 (이력 생성 예상)
        generator.save_strategy("005930", VALID_STRATEGY_CODE + "\n# v2")

        history_dir = temp_strategies_dir / "history"
        history_files = list(history_dir.glob("strategy_005930_v*.py"))
        assert len(history_files) >= 1, "이력 파일이 생성되지 않았음"
