## 1. 프로젝트 정의 (Project Definition)

* **목표**: 사용자가 입력한 **복수의 한국 주식 종목 코드**를 대상으로, AI가 각 종목의 특성에 맞는 매매 전략을 스스로 코딩하고 최적화하는 자가 진화형 퀀트 시스템 구축.
* **핵심 가치**: 종목별로 다른 변동성과 패턴을 AI가 학습하여, 개별 종목에 특화된 `strategy.py`를 실시간으로 생성함.

## 2. 구체적 기능 명세 (Detailed Specifications)

### [F-01] 한국 주식 멀티 타겟팅 (K-Stock Multi-Input)

* **입력**: `005930, 000660, 035420` 등 콤마로 구분된 종목 코드 리스트.
* **처리**: 입력된 코드를 리스트화하여 순차적 또는 병렬로 백테스팅 수행.
* **데이터**: `FinanceDataReader` 또는 `pykrx` 라이브러리를 사용하여 네이버 금융/KRX로부터 일봉/분봉 데이터를 추출.

### [F-02] 종목별 개별 진화 루프 (Per-Stock Evolution)

* **로직**: 전체 종목 공통 전략이 아닌, **종목별 최적 파라미터**를 AI가 제안.
* **프롬프트**: "삼성전자(005930)의 최근 20일 변동성은 X%입니다. 이 특성에 맞는 스캘핑 로직을 `strategy.py`에 반영하세요."
* **파일 관리**: `strategies/strategy_{code}.py` 형태로 종목별 전략 파일을 동적 생성 및 관리.

### [F-03] 통합 대시보드 (Integrated UX)

* **Sidebar**: 종목 코드 입력창 및 현재 진화 중인 종목 리스트 상태 표시.
* **Main**: 선택된 종목의 **[이전 코드 vs 현재 코드]** Diff 뷰 및 수익률 차트.
* **Status**: AI의 사고 과정(Reasoning)을 실시간 로그로 출력하여 "진행 기록" 점수 확보.

## 3. 기술 아키텍처 (Technical Architecture)

* **Data Layer**: `FinanceDataReader` (한국 거래소 종목 지원)
* **Engine Layer**: `Dynamic Importer`를 통한 종목별 `.py` 스크립트 실행.
* **AI Layer**: Cursor (Claude 3.5 Sonnet) 기반 소스코드 재작성 엔진.
* **UI Layer**: `Streamlit` (Multi-tab 지원으로 종목별 결과 분리).


작성하신 검증 및 품질 보증 계획을 Cursor가 구조적으로 완벽히 이해하고 실행할 수 있도록 최적화된 **Markdown 형식**으로 정리해 드립니다. 이 내용을 `docs/PRD.md` 또는 `docs/QA_PLAN.md` 파일에 그대로 붙여넣으시면 됩니다.

---

## 4. 검증 및 품질 보증 계획 (Verification & QA Plan)
### [V-01] Pytest 기반 자동 통합 테스트 (Automated Testing)
* **단위 테스트 (Unit Test)**
* `stock_code.py`: 한국 주식 종목 코드 유효성(6자리 숫자 등) 검사 로직 검증.
* `data_fetcher.py`: `FinanceDataReader` 연동 및 데이터 프레임 반환 정상 여부 확인.
* `pytest` 프레임워크를 사용하여 빌드/진화 루프 시작 시마다 수행.

* **통합 테스트 (Integration Test)**
* **전체 파이프라인 검증**: `데이터 수집 → AI 전략 생성 → 백테스트 수행 → 결과 도출` 프로세스가 1분 내에 지연 없이 종료되는지 확인.

* **테스트 자동화 (Gatekeeper)**
* `run_tests.py` 스크립트를 구축하여 전체 테스트 케이스(10건 이상) 통과 시에만 메인 엔진 가동을 허용하는 **Gatekeeper** 메커니즘 적용.

### [V-02] AI 생성 코드 가드레일 (AI Code Guardrail)
* **정적 보안 검사 (AST Analysis)**
* 파이썬 `ast` 라이브러리를 활용하여 AI가 생성한 소스코드 내 위험 모듈(`os`, `subprocess`, `shutil`, `builtins.eval` 등) 임포트 및 실행 시도를 사전에 탐지하여 차단.

* **런타임 샌드박스 검증 (Runtime Sandbox)**
* 생성된 전략 코드를 메인 엔진에 로드하기 전, **가상 데이터(Dummy Data)**를 투입하여 실제 실행 환경과 동일한 테스트 수행.
* `ZeroDivisionError`, `Type Mismatch`, `Memory Leak` 등 런타임 에러 발생 여부를 사전 확인.

* **형식 규격 준수 (Schema Validation)**
* `calculate_signals` 함수의 출력 데이터 타입이 `pandas.DataFrame`인지 검증.
* 필수 컬럼(`signal`) 존재 여부 및 데이터 값의 유효 범위(`[-1, 0, 1]`)를 `isinstance` 및 스키마 체크 로직으로 검증.

### [V-03] CI/CD 및 진행 이력 자동화 (CI/CD & Progress Logging)

* **GitHub Actions 워크플로우**
* 코드 Push/PR 시 `flake8`을 이용한 린트 체크 수행.
* `pytest` 기반의 자동 빌드 테스트(`ci.yml`)를 연동하여 배포 안정성을 확보함.

* **버전 관리 및 자동 롤백 (Version Control)**
* 진화된 각 세대별 코드를 `strategies/archive/` 디렉토리에 시계열(Timestamp) 기반으로 자동 저장.
* 백테스트 성과가 이전 세대보다 낮거나 가드레일 검증 실패 시, 즉시 최적 상태의 이전 버전(`Stable`)으로 **자동 롤백** 수행.

* **AI 기반 자동 리포팅 (Auto-Documentation)**
* 매 스프린트/진화 루프 종료 시 `code-review-report.md`를 자동 업데이트.
* AI의 코드 개선 이력, 보안 검사 통과 여부, 주요 백테스트 지표(수익률, MDD 등) 변화를 투명하게 기록.