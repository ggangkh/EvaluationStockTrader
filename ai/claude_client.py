"""
Claude API를 사용한 전략 코드 생성 클라이언트.

환경변수 ANTHROPIC_API_KEY에서 API 키를 로드한다.
프롬프트에 종목 코드, 변동성, 최근 수익률 정보를 포함하여
generate_signals(df) 함수를 구현한 Python 코드를 요청한다.
"""
import os
import re
from typing import Optional

import anthropic


# 프롬프트 상수
_SYSTEM_PROMPT = """당신은 한국 주식 퀀트 전략 전문가입니다.
주어진 종목 분석 정보를 바탕으로 매매 전략을 Python 코드로 작성해주세요.

반드시 다음 인터페이스를 준수하세요:
- 함수명: generate_signals(df: pd.DataFrame) -> pd.Series
- 입력 df 컬럼: Open, High, Low, Close, Volume (인덱스: 날짜)
- 반환값: pd.Series (값: 1=매수, -1=매도, 0=홀드, 인덱스=날짜)

코드 작성 규칙:
- import pandas as pd 는 반드시 포함
- 함수 외부에 전역 상태 금지
- 복잡한 외부 라이브러리 사용 금지 (pandas, numpy만 허용)
- 코드 블록(```python ... ```)으로 감싸서 응답
"""

_USER_PROMPT_TEMPLATE = """종목 코드: {code}
기간: {start} ~ {end}

[종목 분석 정보]
{analysis_summary}

[이전 전략 성과]
{prev_performance}

위 정보를 바탕으로 이 종목에 최적화된 매매 전략 코드를 작성해주세요.
이전 전략의 문제점을 개선하고, 수익률을 높일 수 있는 전략을 제안해주세요.
"""


class ClaudeClient:
    """
    Claude API를 통해 전략 코드를 생성하는 클라이언트.

    Attributes:
        client: Anthropic SDK 클라이언트 인스턴스
        model: 사용할 Claude 모델 이름
        max_tokens: 응답 최대 토큰 수 (코드 생성이므로 충분히 확보)
    """

    def __init__(self, model: str = "claude-sonnet-4-6", max_tokens: int = 2048):
        """
        Claude API 클라이언트를 초기화한다.

        Args:
            model: 사용할 Claude 모델 (기본값: claude-sonnet-4-6)
            max_tokens: 응답 최대 토큰 수 (기본값: 2048)

        Raises:
            EnvironmentError: ANTHROPIC_API_KEY 환경변수가 설정되지 않은 경우
        """
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.\n"
                "설정 방법: export ANTHROPIC_API_KEY='your-api-key-here'"
            )
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens

    def generate_strategy_code(
        self,
        code: str,
        start: str,
        end: str,
        analysis_summary: str,
        prev_performance: str,
    ) -> str:
        """
        종목 분석 정보를 바탕으로 전략 코드를 생성한다.

        Args:
            code: 종목 코드 (6자리 숫자)
            start: 백테스팅 시작일 (YYYY-MM-DD)
            end: 백테스팅 종료일 (YYYY-MM-DD)
            analysis_summary: 종목 특성 분석 텍스트 (stock_analyzer.py 출력)
            prev_performance: 이전 세대 전략 성과 텍스트

        Returns:
            추출된 Python 코드 문자열 (generate_signals 함수 포함)

        Raises:
            ValueError: AI 응답에서 Python 코드 블록을 찾을 수 없는 경우
            anthropic.APIError: API 호출 실패 시
        """
        user_prompt = _USER_PROMPT_TEMPLATE.format(
            code=code,
            start=start,
            end=end,
            analysis_summary=analysis_summary,
            prev_performance=prev_performance,
        )

        message = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )

        response_text = message.content[0].text
        return self._extract_code(response_text)

    def _extract_code(self, response_text: str) -> str:
        """
        AI 응답 텍스트에서 Python 코드 블록을 추출한다.

        Args:
            response_text: Claude API 응답 전체 텍스트

        Returns:
            추출된 Python 코드 문자열

        Raises:
            ValueError: ```python 코드 블록이 없는 경우
        """
        pattern = r"```python\s*(.*?)\s*```"
        matches = re.findall(pattern, response_text, re.DOTALL)

        if not matches:
            raise ValueError(
                "AI 응답에서 Python 코드 블록을 찾을 수 없습니다. "
                f"응답 미리보기: {response_text[:200]}"
            )

        # 가장 긴 코드 블록 반환 (generate_signals 함수 포함 가능성 높음)
        return max(matches, key=len)


if __name__ == "__main__":
    import sys

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.")
        print("테스트를 건너뜁니다.")
        sys.exit(0)

    client = ClaudeClient()
    print("Claude API 클라이언트 초기화 성공")

    # 코드 추출 로직만 단위 테스트 (API 호출 없음)
    sample_response = '''
다음은 제안하는 전략 코드입니다:

```python
import pandas as pd


def generate_signals(df: pd.DataFrame) -> pd.Series:
    """RSI 기반 매매 전략."""
    close = df["Close"]
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, 1e-10)
    rsi = 100 - (100 / (1 + rs))
    signals = pd.Series(0, index=df.index, dtype=int)
    signals[rsi < 30] = 1   # 과매도 -> 매수
    signals[rsi > 70] = -1  # 과매수 -> 매도
    return signals
```
    '''

    extracted = client._extract_code(sample_response)
    assert "generate_signals" in extracted, "generate_signals 함수가 없습니다"
    assert "import pandas" in extracted, "pandas import가 없습니다"
    print("코드 추출 로직 검증 통과")
