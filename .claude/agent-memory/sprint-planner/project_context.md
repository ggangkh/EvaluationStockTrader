---
name: project_context
description: 한국 주식 자가 진화형 퀀트 시스템 프로젝트의 기술 스택, 아키텍처, 마일스톤 핵심 정보
type: project
---

# 프로젝트: EvaluationStockTrader

**목표:** 복수의 한국 주식 종목에 대해 AI가 종목별 최적 매매 전략을 자동 생성/진화시키는 퀀트 시스템

**전체 기간:** 8주 (4개 Phase, 각 2주 2개 스프린트)

**Why:** 한국 주식(KRX) 시장 특성(상하한가 30%, 수수료 0.015%, 세금 0.2%)을 반영하는 AI 자가 진화 전략 시스템 구현

**How to apply:** 스프린트 계획 시 한국 주식 규정과 FinanceDataReader 필수 사용을 항상 반영할 것

## 기술 스택

| 레이어 | 기술 |
|--------|------|
| Data | FinanceDataReader (KRX 종목 직접 지원, PRD 필수) |
| Engine | Python importlib 동적 임포트 |
| AI | Claude API (Anthropic SDK) |
| UI | Streamlit (Multi-tab) |
| 백테스팅 | 자체 구현 (경량, 외부 라이브러리 최소화) |

## Phase 현황 (2026-03-13 기준)

- Phase 1 (Sprint 1-2): 데이터 수집 및 기본 백테스팅 — Sprint 1 완료
- Phase 2 (Sprint 3-4): AI 전략 생성 엔진 — Sprint 2 완료 (구현 완료, 2026-03-13)
- Phase 3 (Sprint 5-6): Streamlit 통합 대시보드 — Sprint 3 계획 수립 완료 (2026-03-13)
- Phase 4 (Sprint 7-8): 멀티 종목 병렬 처리 및 최적화

## 마일스톤

| 마일스톤 | 시점 | 산출물 |
|----------|------|--------|
| M1 | Phase 1 완료 (2주차) | CLI로 단일 종목 백테스팅 |
| M2 | Phase 2 완료 (4주차) | CLI로 AI 전략 자동 생성 |
| M3 | Phase 3 완료 (6주차) | Streamlit UI 통합 |
| M4 | Phase 4 완료 (8주차) | 멀티 종목 + 데모 모드 |

## 스프린트 진행 이력

- Sprint 1: 구현 완료 (2026-03-13)
  - 계획 파일: docs/sprint/sprint1.md
  - 산출물: main.py, utils/stock_code.py, utils/data_fetcher.py, engine/backtester.py, strategies/base_strategy.py, strategies/strategy_default.py
  - 검증 결과: 삼성전자(005930) -15.76%, SK하이닉스(000660) +0.14%

- Sprint 2: 구현 완료 (2026-03-13)
  - 계획 파일: docs/sprint/sprint2.md
  - 브랜치: sprint2
  - 산출물: ai/claude_client.py, ai/strategy_generator.py, utils/stock_analyzer.py, engine/strategy_loader.py, engine/evolution.py, main.py(--evolve 옵션 추가)
  - 완료 기준: `python main.py --codes 005930 --evolve --generations 3` 3세대 진화 완료

- Sprint 3: 계획 수립 완료 (2026-03-13), 구현 미시작
  - 계획 파일: docs/sprint/sprint3.md
  - 브랜치: sprint3
  - 주요 태스크 (7개):
    - Task 1: requirements.txt plotly 추가 + app.py 스켈레톤
    - Task 2: Sidebar 레이아웃 + 종목 입력 상태 관리 (F-03-1, F-03-2)
    - Task 3: 진화 실행 통합 — evolution.py wrapping + 로그 캡처 (F-03-6)
    - Task 4: 수익률 차트 탭 — Plotly 바 차트 + 지표 테이블 (F-03-3)
    - Task 5: 코드 Diff 탭 — difflib HtmlDiff (F-03-4)
    - Task 6: AI 로그 탭 — expander + 결과 카드 (F-03-5)
    - Task 7: 전체 통합 검증 및 엣지 케이스 처리
  - 산출물 목표: app.py (신규, ~200줄), requirements.txt (plotly 추가)
  - 완료 기준: `streamlit run app.py` → localhost:8501 대시보드 접속, 진화 실행 후 3개 탭 모두 정상 렌더링

## ROADMAP 노트
- ROADMAP에서 Phase 2는 "Sprint 3-4"로 표기되어 있으나, 실제 스프린트 번호는 Sprint 2 (코드베이스에서 sprint2 브랜치 사용)
- ROADMAP에서 Phase 3는 "Sprint 5-6"으로 표기되어 있으나, 실제 스프린트 번호는 Sprint 3 (코드베이스에서 sprint3 브랜치 사용)
- 스프린트 번호 체계: ROADMAP은 Phase별 순번, 실제 파일은 전체 통합 순번(sprint1, sprint2, sprint3...)
- evolution.py 무수정 원칙: Streamlit에서 run_evolution()을 wrapping하여 사용, 기존 CLI 코드를 건드리지 않음
