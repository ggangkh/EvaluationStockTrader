# Sprint 3 코드 리뷰 보고서

**리뷰 대상**: Sprint 3 구현 전체 (`app.py` 신규, `requirements.txt` 수정)
**리뷰 일시**: 2026-03-13
**리뷰어**: sprint-close agent (자동 리뷰)

---

## 요약

| 구분 | 건수 |
|------|------|
| Critical | 0 |
| Important | 2 |
| Suggestion | 3 |

Critical 이슈 없음. 구현은 전반적으로 Karpathy 단순함 원칙에 잘 부합합니다.

---

## Important 이슈

### [I-01] `app.py` — 상대 경로 의존성 (cwd 종속)

**파일**: `app.py`, `run_evolution_with_log()` 함수 (93~96번 줄)

**문제**: `Path("strategies/strategy_{code}.py")`, `Path("strategies/strategy_default.py")` 등 상대 경로를 사용합니다. Streamlit은 `streamlit run app.py` 실행 시 cwd가 app.py가 있는 디렉토리여야 정상 동작합니다. 다른 디렉토리에서 실행하면 경로를 찾지 못합니다.

**영향**: 프로젝트 루트가 아닌 디렉토리에서 Streamlit을 실행하면 전략 파일을 찾지 못해 진화 실행 실패.

**완화 방안**: Sprint 2 이월 이슈와 동일 — `Path(__file__).parent` 기반 절대 경로로 변경. Sprint 4에서 처리 권장.

---

### [I-02] `app.py` — AI 로그 탭 들여쓰기 버그 (로그 없을 때 결과 카드 미표시)

**파일**: `app.py`, 387~416번 줄

**문제**: `if not log_lines:` 블록 아래 들여쓰기 레벨을 보면, `st.subheader("세대별 진화 결과 요약")` 이하 세대별 결과 카드와 JSON 뷰어 코드가 `else` 블록 밖에 위치합니다. 즉, 로그가 있든 없든 결과 카드 섹션이 항상 렌더링되나, `selected_code_log` 변수가 정의된 상태라면 실제 동작에는 문제가 없습니다. 그러나 의도와 다른 레이아웃이 발생할 수 있습니다.

**구체적으로**: `if not log_lines: st.warning(...)` 이후의 `else:` 없이 바로 `st.divider()`로 이어지므로, 로그가 없을 때도 "세대별 진화 결과 요약" 섹션이 표시됩니다.

**영향**: UX 혼선 — 로그가 없어도 빈 결과 카드 섹션이 표시됨. 기능 오류는 아님.

**수정 방법**: `st.subheader("세대별 진화 결과 요약")` 이하를 `else:` 블록 안으로 이동하거나, 별도의 `if results:` 가드로 감쌀 것.

---

## Suggestion

### [S-01] `app.py` — `selected_code_log` 미정의 가드 없음

**파일**: `app.py`, 408번 줄 (`log_file = Path(f"logs/evolution_{selected_code_log}.json")`)

**문제**: `if not st.session_state.ai_logs:` 분기의 `else` 내부에서 `selected_code_log`를 정의하지만, I-02 이슈로 인해 들여쓰기가 맞지 않을 경우 `selected_code_log`가 미정의 상태에서 참조될 수 있습니다.

**권장**: `selected_code_log` 변수 사용 전 `if "selected_code_log" in locals()` 가드 또는 구조 리팩토링.

---

### [S-02] `app.py` — `run_evolution_with_log()` 세대별 버전 캡처 로직 불완전

**파일**: `app.py`, 114~121번 줄

**문제**: 버전 캡처 시 `strategies/history/strategy_{code}_v{gen}.py`를 확인하지만, 진화 실행 직후 해당 파일이 없으면 `strategies/strategy_{code}.py`로 폴백합니다. 롤백된 세대의 경우 현재 파일(이전 전략)과 동일한 내용이 누적되어 버전 목록이 실제 변화를 반영하지 못할 수 있습니다.

**권장**: 롤백 시 이전 버전 파일(`v{gen-1}.py`)을 명시적으로 읽어 버전 리스트에 추가하는 로직으로 개선.

---

### [S-03] Sprint 2 이월 이슈 미해결

아래 Important 이슈들이 Sprint 3에서도 미해결 상태입니다:

- `engine/strategy_loader.py`, `ai/strategy_generator.py`: 상대 경로 `Path("strategies/...")` → `Path(__file__).parent.parent / "strategies"` 기반 절대 경로로 변경 필요
- `ai/strategy_generator.py` `validate_code_syntax()`: `os`, `subprocess`, `sys` 등 위험 모듈 임포트 차단 정적 분석 미구현
- `main.py` `--start`/`--end` 기본값 하드코딩 (`"2024-01-01"`) — 동적 날짜 계산 미적용

**권장**: Sprint 4 시작 전 이월 이슈를 정리하는 별도 태스크 설정.

---

## 잘된 점

- **Karpathy 단순함 원칙 준수**: `app.py` 단일 파일에 모든 Streamlit 로직 집중. 불필요한 추상화 없음.
- **evolution.py 무수정 원칙 준수**: `contextlib.redirect_stdout` wrapping으로 기존 코드 변경 없이 로그 캡처.
- **한국어 docstring 완비**: `validate_and_parse_codes()`, `run_evolution_with_log()` 모두 Args/Returns 명시.
- **에러 처리 명확**: `EnvironmentError` (API 키 미설정)와 일반 `Exception` 분리 처리.
- **임포트 정리**: 파일 최상단에 모든 임포트 집중, 중복 없음.
- **session_state 활용**: 4개 키 초기화 및 진화 결과 누적 저장 구조 명확.
