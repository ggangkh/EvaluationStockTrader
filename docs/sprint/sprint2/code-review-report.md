# Sprint 2 코드 리뷰 보고서

> 리뷰 일자: 2026-03-13
> 리뷰 대상: Sprint 2 신규 구현 파일 (T-01 ~ T-06)
> 리뷰어: sprint-close agent

---

## 리뷰 대상 파일

| 파일 | 태스크 | 라인 수 |
|------|--------|---------|
| `ai/claude_client.py` | T-01 | ~110 |
| `utils/stock_analyzer.py` | T-02 | ~90 |
| `ai/strategy_generator.py` | T-03 | ~100 |
| `engine/strategy_loader.py` | T-04 | ~80 |
| `engine/evolution.py` | T-05 | ~135 |
| `main.py` (--evolve 추가) | T-06 | ~80 (추가분) |

---

## 이슈 요약

| 등급 | 건수 |
|------|------|
| Critical | 0 |
| Important | 2 |
| Suggestion | 4 |

---

## Critical 이슈 (0건)

없음.

---

## Important 이슈 (2건)

### [IMP-01] `engine/strategy_loader.py` — 상대 경로 의존성

**파일:** `engine/strategy_loader.py`, `ai/strategy_generator.py`
**라인:** `DEFAULT_STRATEGY_PATH = Path("strategies/strategy_default.py")`, `STRATEGIES_DIR = Path("strategies")`

**문제:** 모든 경로 상수가 현재 작업 디렉토리(cwd) 기준 상대 경로로 하드코딩되어 있습니다. `python engine/strategy_loader.py`처럼 다른 디렉토리에서 실행하면 경로를 찾지 못합니다.

**영향:** 진화 루프가 프로젝트 루트가 아닌 다른 디렉토리에서 실행될 경우 `FileNotFoundError` 발생 가능.

**권장 수정:** `Path(__file__).parent.parent / "strategies"` 방식으로 파일 기반 절대 경로 사용.

**우선순위:** Phase 3(Streamlit) 통합 전 수정 권장. 현재 CLI 사용 환경(프로젝트 루트에서 실행)에서는 문제 없음.

---

### [IMP-02] `engine/evolution.py` — AI 생성 코드에 위험 모듈 임포트 차단 미구현

**파일:** `ai/strategy_generator.py`의 `validate_code_syntax()`
**라인:** 29-46

**문제:** `compile()`은 Python 문법만 검증하고, `import os`, `import subprocess` 등 시스템 접근 모듈 임포트를 차단하지 않습니다. AI가 생성한 코드가 `os.system()` 등을 호출할 경우 보안 위험이 있습니다.

**영향:** AI 생성 코드의 보안 격리가 불완전함. `importlib`를 통해 코드가 실행되므로 위험 모듈 호출이 실제 시스템에 영향 가능.

**권장 수정:** `validate_code_syntax()` 또는 별도 함수에서 `import os`, `import subprocess`, `import sys` 등 위험 임포트 키워드 목록을 검사하는 정적 분석 추가.

**우선순위:** 내부 개발 환경에서는 위험도 낮으나, Phase 3 다중 사용자 환경 전에 수정 권장.

---

## Suggestion (4건)

### [SUG-01] `ai/claude_client.py` — 미사용 import

**파일:** `ai/claude_client.py`, 라인 11
```python
from typing import Optional
```
`Optional`이 실제로 사용되지 않습니다. 제거하면 코드가 더 깔끔해집니다.

---

### [SUG-02] `engine/evolution.py` — `_save_history`가 진화 중간에 호출되지 않음

**파일:** `engine/evolution.py`, 라인 228
진화 루프가 완료된 후에만 이력을 저장합니다. 진화 도중 프로세스가 중단되면 이력이 저장되지 않습니다.

**권장:** 각 세대 완료 후 이력을 저장하여 중간 결과 보존.

---

### [SUG-03] `engine/evolution.py` — `_format_performance_text`의 `generation == 1` 조건 불일치

**파일:** `engine/evolution.py`, 라인 68
```python
if result is None or generation == 1:
```
`generation == 1`이어도 기준 백테스팅 결과(`prev_result`)가 있을 수 있습니다. 이 경우 1세대에 기준 수익률 정보가 AI에게 전달되지 않아 최적화 기회를 놓칩니다.

**권장:** `generation == 1` 조건 제거하고 `result is None`만 유지.

---

### [SUG-04] `utils/stock_analyzer.py` — `if __name__ == "__main__"` 블록에서 중복 import

**파일:** `utils/stock_analyzer.py`, 라인 431
```python
if __name__ == "__main__":
    import numpy as np
```
파일 상단에 이미 `import numpy as np`가 있어 중복 임포트입니다. 제거해도 동작에는 문제 없으나 혼란을 줄 수 있습니다.

---

## 종합 평가

Sprint 2 구현은 전반적으로 설계 의도에 충실하고 Karpathy 원칙(단순함, 직접 실행 가능 구조)을 잘 따르고 있습니다.

- **한국어 docstring**: 모든 public 함수에 포함되어 있어 기준을 충족합니다.
- **에러 처리**: `EnvironmentError` 명확한 안내 메시지, importlib 폴백, 진화 세대별 오류 격리가 잘 구현되어 있습니다.
- **코드 구조**: 단방향 의존성(evolution -> analyzer, claude_client, strategy_generator, strategy_loader, backtester)이 잘 지켜졌습니다.

**Critical 이슈 없음**으로 PR 머지 진행 가능합니다. [IMP-01], [IMP-02]는 Phase 3 시작 전에 해결을 권장합니다.
