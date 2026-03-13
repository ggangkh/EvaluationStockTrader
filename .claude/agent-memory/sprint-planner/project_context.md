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
- Phase 3 (Sprint 5-6): Streamlit 통합 대시보드 — Sprint 3 완료 (2026-03-13)
- Phase 4 (Sprint 7-8): 멀티 종목 병렬 처리 및 최적화 — Sprint 4 계획 수립 완료 (2026-03-13)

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

- Sprint 3: 구현 완료 (2026-03-13)
  - 계획 파일: docs/sprint/sprint3.md
  - 브랜치: sprint3
  - 산출물: app.py (~417줄 — Sidebar, 수익률 차트 탭, 코드 Diff 탭, AI 로그 탭, 진화 실행 통합)
  - 완료 기준 달성: `streamlit run app.py` → localhost:8501 대시보드, 3개 탭 모두 정상 렌더링

- Sprint 4: 계획 수립 완료 (2026-03-13), 구현 미시작
  - 계획 파일: docs/sprint/sprint4.md (writing-plans 형식, 코드 예시 포함)
  - 브랜치: sprint4
  - 주요 태스크 (6개):
    - Task 1: engine/multi_runner.py — 멀티 종목 순차/병렬 실행기 (F-01-7)
    - Task 2: app.py — 종목별 동적 탭 분리 (F-03-7)
    - Task 3: app.py — 전 종목 성과 비교 테이블 (F-03-8)
    - Task 4: 에러 핸들링 강화 (재시도, 종목 수 상한, API 키 오류 구분)
    - Task 5: 데모 모드 (demo/demo_data.py, --demo CLI, API 키 미설정 자동 감지)
    - Task 6: README.md 작성 및 docstring 정리
  - 산출물 목표: engine/multi_runner.py, demo/__init__.py, demo/demo_data.py, README.md, app.py 수정, main.py 수정, utils/data_fetcher.py 수정
  - 계획 문서 구조: 스프린트 개요 테이블 + 스프린트 목표 서술 + 완료 기준(상단) + 구현 범위 + 의존성/리스크 + Task별 Step + Playwright MCP 검증 + 예상 산출물 + 기술 참고사항

## ROADMAP 노트
- ROADMAP에서 Phase 2는 "Sprint 3-4"로 표기되어 있으나, 실제 스프린트 번호는 Sprint 2 (코드베이스에서 sprint2 브랜치 사용)
- ROADMAP에서 Phase 3는 "Sprint 5-6"으로 표기되어 있으나, 실제 스프린트 번호는 Sprint 3 (코드베이스에서 sprint3 브랜치 사용)
- 스프린트 번호 체계: ROADMAP은 Phase별 순번, 실제 파일은 전체 통합 순번(sprint1, sprint2, sprint3...)
- evolution.py 무수정 원칙: Streamlit에서 run_evolution()을 wrapping하여 사용, 기존 CLI 코드를 건드리지 않음
