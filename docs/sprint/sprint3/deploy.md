# Sprint 3 배포 및 검증 체크리스트

**스프린트**: Sprint 3 — Streamlit 통합 대시보드
**완료일**: 2026-03-13
**브랜치**: sprint3

---

## 자동 검증 완료 항목

- ✅ **문법 검증**: `python -c "import ast; ast.parse(open('app.py').read())"` 통과
- ✅ **의존성 확인**: `python -c "import plotly; import streamlit"` 통과
- ✅ **requirements.txt 업데이트**: `plotly>=5.0` 추가 확인
- ✅ **app.py 구현 완료**: Sidebar + 3-Tab 레이아웃 (수익률 차트 / 코드 Diff / AI 로그)
- ✅ **모듈 임포트 구조 검증**: `from engine.evolution import GenerationResult, run_evolution` 정상 참조
- ✅ **session_state 초기화**: `evolution_results`, `ai_logs`, `strategy_versions`, `last_code` 4개 키 초기화 확인
- ✅ **한국어 docstring**: `validate_and_parse_codes()`, `run_evolution_with_log()` 함수 docstring 포함 확인

---

## 수동 검증 필요 항목

> ANTHROPIC_API_KEY가 없거나 streamlit 서버 실행이 필요한 항목은 수동으로 검증합니다.

### 환경 준비

```bash
# 1. 의존성 설치 (최초 1회)
pip install -r requirements.txt

# 2. Streamlit 앱 실행
streamlit run app.py
```

### 기본 UI 검증

- ⬜ **앱 접속**: `streamlit run app.py` 실행 후 `http://localhost:8501` 접속 확인
- ⬜ **타이틀 표시**: "AI 퀀트 트레이더 — 자가 진화형 매매 전략" 텍스트 표시 확인
- ⬜ **레이아웃**: "수익률 차트", "코드 Diff", "AI 로그" 탭 3개 표시 확인
- ⬜ **빈 상태 메시지**: 각 탭 클릭 시 "진화를 먼저 실행해야" 안내 메시지 표시 확인

### Sidebar 검증

- ⬜ **종목 코드 입력 필드**: Sidebar에 텍스트 입력 필드 표시 확인
- ⬜ **세대 수 슬라이더**: min=1, max=10, default=3 슬라이더 표시 확인
- ⬜ **백테스팅 날짜 입력**: 시작일/종료일 날짜 선택 필드 표시 확인
- ⬜ **"진화 시작" 버튼**: primary 스타일 버튼 표시 확인

### 종목 코드 실시간 검증 피드백

- ⬜ **유효한 코드 입력**: `005930` 입력 시 초록색 "유효한 종목 1개: 005930" 피드백 표시
- ⬜ **영문자 코드 오류**: `ABC` 입력 시 빨간색 에러 메시지 표시
- ⬜ **5자리 코드 오류**: `12345` 입력 시 빨간색 에러 메시지 표시
- ⬜ **잘못된 코드로 버튼 클릭**: `ABCDEF` 입력 후 "진화 시작" 클릭 시 에러만 표시 (진화 실행 안 됨)

### API 키 오류 메시지 검증

- ⬜ **API 키 미설정 상태에서 진화 시작**: `005930` 입력 후 "진화 시작" 클릭 시
  `ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.` 안내 메시지 표시 확인

### 실제 진화 실행 검증 (ANTHROPIC_API_KEY 필요)

```bash
export ANTHROPIC_API_KEY='your-actual-api-key'
streamlit run app.py
```

- ⬜ **진화 실행**: `005930` 입력 + 세대 수 1 + "진화 시작" 클릭 시 `st.status` 진행 표시 확인
- ⬜ **진행 바**: 진화 실행 중 `st.progress` 진행률 표시 확인
- ⬜ **완료 후 Sidebar 상태**: 진화 완료 후 "진화 상태" 섹션에 종목/세대/채택수/최고수익률 표시 확인

### 수익률 차트 탭 검증 (진화 실행 후)

- ⬜ **바 차트 렌더링**: 세대 수만큼 막대 표시, 채택=초록/롤백=빨강 색상 확인
- ⬜ **지표 테이블**: 세대, 수익률, 최대낙폭, 거래 횟수, 승률, 채택 컬럼 테이블 표시 확인
- ⬜ **종목 선택 드롭다운**: 복수 종목 실행 시 selectbox에서 종목 전환 가능 확인

### 코드 Diff 탭 검증 (진화 실행 후)

- ⬜ **버전 선택 드롭다운**: v0(기본), v1(1세대) 등 버전 목록 표시 확인
- ⬜ **HTML Diff 렌더링**: 추가 줄=초록, 삭제 줄=빨강, 변경 줄=노란색 Diff 표시 확인
- ⬜ **스크롤 가능**: Diff 뷰 내 스크롤 동작 확인
- ⬜ **같은 버전 선택 경고**: 동일 버전 선택 시 "서로 다른 버전을 선택해주세요" 메시지 확인

### AI 로그 탭 검증 (진화 실행 후)

- ⬜ **전체 로그 expander**: "전체 실행 로그 보기" 접기/펼치기 동작 확인
- ⬜ **세대별 결과 카드**: 각 세대별 수익률/승률/최대낙폭 metric 카드 표시 확인
- ⬜ **채택/롤백 색상**: 채택 세대=초록(normal), 롤백 세대=빨강(inverse) delta_color 확인
- ⬜ **JSON 뷰어**: `logs/evolution_{code}.json` 파일 내용 JSON 형식 표시 확인

---

## 이월 개선 사항 (Sprint 4 검토)

Sprint 2 코드 리뷰에서 도출된 Important 이슈 중 Sprint 3에서도 미완료된 항목:

- ⬜ `engine/strategy_loader.py`, `ai/strategy_generator.py`: 상대 경로를 `Path(__file__)` 기반 절대 경로로 변경
- ⬜ `ai/strategy_generator.py`: `validate_code_syntax()`에 위험 모듈(os, subprocess, sys) 임포트 차단 추가
- ⬜ `main.py` `--start`/`--end` 기본값 동적 계산 (현재 하드코딩)
- ⬜ `engine/backtester.py` 상하한가 초과 시 매도 시그널 처리 로직 개선
