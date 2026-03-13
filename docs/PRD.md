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
