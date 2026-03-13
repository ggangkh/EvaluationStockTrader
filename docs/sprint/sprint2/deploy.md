# Sprint 2 배포 및 검증 체크리스트

> 생성일: 2026-03-13
> 브랜치: sprint2
> Phase: Phase 2 - AI 전략 생성 엔진

---

## 자동 검증 완료 항목

아래 항목들은 sprint-close 시점에 자동으로 실행하여 검증 완료된 항목입니다.

### 모듈 임포트 검증

- ✅ `from ai.claude_client import ClaudeClient` — import 성공
- ✅ `from utils.stock_analyzer import analyze_stock` — import 성공
- ✅ `from ai.strategy_generator import save_strategy` — import 성공
- ✅ `from engine.strategy_loader import load_strategy` — import 성공
- ✅ `from engine.evolution import run_evolution` — import 성공

### CLI 옵션 검증

- ✅ `python main.py --help` — `--evolve`, `--generations` 옵션 표시 확인
- ✅ `ANTHROPIC_API_KEY="" python main.py --codes 005930 --evolve` — `ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다` 오류 메시지 출력 확인

### 하위 호환성 검증

- ✅ `python main.py --codes 005930` — Sprint 1 백테스팅 모드 정상 동작 (--evolve 없이 기본 백테스팅)

### 단위 검증 (구현 중 확인)

- ✅ `python -m ai.claude_client` — ANTHROPIC_API_KEY 없으면 안내 메시지 출력
- ✅ `python -m utils.stock_analyzer` — 종목 분석 검증 통과
- ✅ `python -m ai.strategy_generator` — 코드 검증/저장/이력 테스트 통과
- ✅ `python -m engine.strategy_loader` — 기본 전략 폴백 및 검증 통과

---

## 수동 검증 필요 항목

아래 항목들은 `ANTHROPIC_API_KEY`가 필요하거나 직접 확인이 필요한 항목입니다.
**배포 전 반드시 아래 체크리스트를 순서대로 수행하세요.**

### 사전 준비

- ⬜ `ANTHROPIC_API_KEY` 환경변수 설정 확인
  ```bash
  echo $ANTHROPIC_API_KEY
  ```

### AI 전략 진화 실행 검증

- ⬜ 3세대 진화 실행
  ```bash
  python main.py --codes 005930 --evolve --generations 3
  ```
  기대 결과:
  - 각 세대별 수익률 변화 콘솔 출력
  - `[채택]` 또는 `[롤백]` 메시지 표시

- ⬜ AI 생성 전략 파일 생성 확인
  ```bash
  ls strategies/strategy_005930.py
  cat strategies/strategy_005930.py
  ```
  기대 결과: `generate_signals` 함수가 포함된 Python 파일 존재

- ⬜ 전략 버전 이력 확인
  ```bash
  ls strategies/history/
  ```
  기대 결과: `strategy_005930_v1.py`, `strategy_005930_v2.py` 등 이력 파일 존재

- ⬜ 진화 이력 JSON 확인
  ```bash
  cat logs/evolution_005930.json
  ```
  기대 결과: 세대별 `total_return`, `adopted` 필드가 기록된 JSON 파일

### 코드 품질 수동 확인

- ⬜ 생성된 `strategy_005930.py`에 `generate_signals(df) -> pd.Series` 인터페이스 준수 확인
- ⬜ `logs/evolution_005930.json`의 `adopted` 필드가 올바르게 기록되는지 확인
- ⬜ 모든 신규 파일의 한국어 docstring 포함 여부 코드 리뷰

### 복수 종목 진화 검증 (선택)

- ⬜ 복수 종목 진화 실행
  ```bash
  python main.py --codes 005930,000660 --evolve --generations 2
  ```
  기대 결과: 두 종목 각각 진화 완료, `logs/evolution_000660.json` 생성

---

## 참고: 배포 필요 사항

이 스프린트는 CLI 도구이며 별도 서버 배포가 필요 없습니다.
다음 항목만 확인하면 배포 완료입니다:

- ⬜ `requirements.txt`에 `anthropic` 패키지 포함 확인
  ```bash
  grep anthropic requirements.txt
  ```
- ⬜ Python 3.10+ 환경에서 실행 확인
- ⬜ `ANTHROPIC_API_KEY` 환경변수를 실행 환경에 설정

---

## 코드 리뷰 결과

코드 리뷰 보고서: [code-review-report.md](code-review-report.md)
