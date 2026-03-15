---
name: EvaluationStockTrader 프로젝트 현황
description: 한국 주식 자가 진화형 퀀트 시스템 프로젝트의 스프린트 완료 이력 및 주요 기술 결정 사항
type: project
---

## 프로젝트 개요

한국 주식 KRX 대상으로 FinanceDataReader 기반 데이터 수집 + Claude API 기반 AI 전략 자동 생성/진화 + Streamlit 대시보드 퀀트 시스템. 총 8스프린트(4 Phase) 계획.

**Why:** 퀀트 전략을 AI가 자동 생성하고 백테스팅으로 검증하는 진화 루프 구현이 핵심 가치.

**How to apply:** 구현 제안 시 Karpathy 단순함 원칙(단일 파일 집중, 불필요한 추상화 금지)을 항상 적용.

## Sprint 완료 이력

### Sprint 1 완료 (2026-03-13)

- **브랜치**: sprint1 (원격 저장소 미설정 상태, GitHub 저장소 연결 필요)
- **구현 내용**: 데이터 파이프라인 (T-01~T-06 전체)
  - `utils/stock_code.py` — 종목 코드 6자리 검증/파싱
  - `utils/data_fetcher.py` — FinanceDataReader 래핑 (재시도 3회)
  - `engine/backtester.py` — KRX 수수료(0.015%)/세금(0.2%)/상하한가(30%) 백테스팅
  - `strategies/base_strategy.py` — 전략 인터페이스
  - `strategies/strategy_default.py` — 이동평균 교차 전략 (단기 5일, 장기 20일)
  - `main.py` — argparse CLI 통합
- **검증 결과**: CLI 시나리오 4건 모두 자동 검증 완료
- **코드 리뷰**: Critical/High 이슈 없음. Medium 이슈 3건 (Sprint 2 개선 예정)
- **검증 보고서**: `docs/sprint/sprint1/deploy.md`

## 주요 기술 결정

- 백테스팅 매수/매도 체결 시점: 시그널 발생 **다음날 시가**
- 초기 투자 자본 기본값: 1,000만원
- 상하한가 초과 시 해당 거래일 전체 건너뜀 (`continue` 처리) — Sprint 2에서 개선 검토 필요

### Sprint 2 완료 (2026-03-13)

- **브랜치**: sprint2 (원격 push 완료: https://github.com/ggangkh/EvaluationStockTrader)
- **PR**: 수동 생성 필요 — https://github.com/ggangkh/EvaluationStockTrader/pull/new/sprint2 (gh CLI 미설치로 자동 생성 불가)
- **구현 내용**: AI 전략 생성 엔진 (T-01~T-06 전체)
  - `ai/claude_client.py` — Anthropic SDK 래핑, 코드 블록 추출
  - `utils/stock_analyzer.py` — 변동성/추세/거래량 분석
  - `ai/strategy_generator.py` — compile() 문법 검증, 버전 이력 관리
  - `engine/strategy_loader.py` — importlib 동적 임포트, 기본 전략 폴백
  - `engine/evolution.py` — 세대별 채택/롤백 진화 루프
  - `main.py` — `--evolve`, `--generations` 옵션 추가
- **검증 결과**: 모듈 import, CLI 옵션, API 키 오류 메시지, 하위 호환성 자동 검증 완료. ANTHROPIC_API_KEY 필요한 실제 진화 실행은 수동 검증 필요
- **코드 리뷰**: Critical 0건, Important 2건 (상대 경로 의존성, AI 코드 보안 격리), Suggestion 4건
- **검증 보고서**: `docs/sprint/sprint2/deploy.md`, `docs/sprint/sprint2/code-review-report.md`

## 주요 기술 결정

- 백테스팅 매수/매도 체결 시점: 시그널 발생 **다음날 시가**
- 초기 투자 자본 기본값: 1,000만원
- 상하한가 초과 시 해당 거래일 전체 건너뜀 (`continue` 처리) — Phase 3 전 개선 검토 필요
- 전략 경로 상수: 상대 경로(cwd 기준) — Phase 3 통합 전 `Path(__file__)` 기반 절대 경로로 수정 필요
- AI 생성 코드 보안: `compile()` 문법 검증만 있고 위험 모듈 차단 미구현 — Phase 3 다중 사용자 환경 전 수정 필요

## Sprint 3 이월 개선 사항 (Important 이슈)

- `engine/strategy_loader.py`, `ai/strategy_generator.py`: 상대 경로를 `Path(__file__)` 기반 절대 경로로 변경
- `ai/strategy_generator.py`: `validate_code_syntax()`에 위험 모듈(os, subprocess, sys) 임포트 차단 정적 분석 추가
- `main.py` `--start`/`--end` 기본값 동적 계산으로 변경 (Sprint 2 이월 미완료)
- `engine/backtester.py` 상하한가 초과 시 매도 시그널 처리 로직 개선 (Sprint 2 이월 미완료)

### Sprint 3 완료 (2026-03-13)

- **브랜치**: sprint3 (원격 push 완료: https://github.com/ggangkh/EvaluationStockTrader)
- **PR**: 수동 생성 필요 — https://github.com/ggangkh/EvaluationStockTrader/pull/new/sprint3 (gh CLI 미설치로 자동 생성 불가)
- **구현 내용**: Streamlit 통합 대시보드 (Task 1~7 전체)
  - `app.py` 신규 — Sidebar + 3-Tab (수익률 차트/코드 Diff/AI 로그)
  - `requirements.txt` — `plotly>=5.0` 추가
  - `run_evolution_with_log()` wrapping 함수 — `contextlib.redirect_stdout` 콘솔 로그 캡처
  - Plotly 바 차트 (채택=초록/롤백=빨강), difflib.HtmlDiff Diff 뷰, 세대별 결과 metric 카드
- **검증 결과**: 문법 검증, 의존성 확인 자동 완료. streamlit UI 동작은 수동 검증 필요
- **코드 리뷰**: Critical 0건, Important 2건 (상대 경로 cwd 종속, AI 로그 탭 들여쓰기 UX), Suggestion 3건
- **검증 보고서**: `docs/sprint/sprint3/deploy.md`, `docs/sprint/sprint3/code-review-report.md`

## Sprint 4 이월 개선 사항 (Important 이슈 누적)

- `engine/strategy_loader.py`, `ai/strategy_generator.py`, `app.py`: 상대 경로 → `Path(__file__)` 기반 절대 경로 변경
- `ai/strategy_generator.py`: 위험 모듈(os, subprocess, sys) 임포트 차단 추가
- `app.py` AI 로그 탭: 들여쓰기 구조 수정 (로그 없을 때 결과 카드 섹션 미표시 버그)
- `main.py` `--start`/`--end` 기본값 동적 계산
- `engine/backtester.py` 상하한가 초과 시 매도 시그널 처리 개선

### Sprint 4 완료 (2026-03-13) — M4 정식 릴리스

- **브랜치**: sprint4 (원격 push 완료: https://github.com/ggangkh/EvaluationStockTrader)
- **main 브랜치**: merge 완료 (no-ff merge, origin/main push 완료)
- **PR**: gh CLI 미설치로 수동 PR 생성 필요 — https://github.com/ggangkh/EvaluationStockTrader/pull/new/sprint4
- **구현 내용**: Phase 4 멀티 종목 병렬 처리 및 최적화
  - `engine/multi_runner.py` — ThreadPoolExecutor 기반 순차/병렬 실행기 (MAX_WORKERS=3, MAX_CODES=10)
  - `demo/demo_data.py` — API 키 없이 체험 가능한 샘플 데이터 생성기
  - `app.py` — 종목별 동적 탭(`st.tabs`), 전 종목 성과 비교 테이블, 데모 모드 배너
  - `main.py` — `--parallel`, `--demo` 옵션 추가
  - `README.md` — 설치/실행 가이드 전체 문서화
- **검증 결과**: multi_runner 모듈 검증, 2종목 백테스팅, app.py 문법 자동 검증 완료
- **코드 리뷰**: Critical/High 이슈 없음. Medium 이슈 3건 (--parallel 단독 사용 시 코드 중복, bare re-raise `as e` 불필요 변수, 데모 데이터 KRX 상하한가 미적용)
- **검증 보고서**: `docs/sprint/sprint4/deploy.md`
- **ROADMAP**: Phase 4 완료 100%, M4 달성

## 프로젝트 완료 상태

전체 4 Phase (Sprint 1~4) 모두 완료. M4 정식 릴리스 달성.
Backlog 항목(실시간 데이터, 포트폴리오 최적화 등)은 향후 별도 스프린트에서 검토.
