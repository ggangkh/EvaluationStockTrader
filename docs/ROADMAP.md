# 프로젝트 로드맵

## 개요
- **목표**: 복수의 한국 주식 종목에 대해 AI가 종목별 최적 매매 전략을 자동 생성/진화시키는 퀀트 시스템
- **전체 예상 기간**: 8주 (4개 Phase, 각 2주 스프린트)
- **현재 진행 단계**: Phase 4 완료 (Sprint 1, 2, 3, 4 완료)
- **팀 규모 가정**: 1-2명 소규모 팀

## 진행 상태 범례
- 완료
- 진행 중
- 예정
- 보류

---

## 프로젝트 현황 대시보드

| 항목 | 상태 |
|------|------|
| 전체 진행률 | 100% (Sprint 4/4 완료, M4 정식 릴리스) |
| 현재 Phase | Phase 4 완료 |
| 다음 마일스톤 | Backlog — 실시간 데이터, 포트폴리오 최적화 등 |

---

## 기술 아키텍처 결정 사항

| 레이어 | 기술 선택 | 이유 |
|--------|-----------|------|
| Data | FinanceDataReader | PRD 필수 요구사항, KRX 종목 직접 지원 |
| Engine | Python importlib 동적 임포트 | 종목별 strategy_{code}.py 런타임 로딩 |
| AI | Claude API (Anthropic SDK) | PRD 명시, 소스코드 재작성 엔진 |
| UI | Streamlit | PRD 명시, Multi-tab 지원, 빠른 프로토타이핑 |
| 백테스팅 | 자체 구현 (경량) | 외부 라이브러리 의존성 최소화, Karpathy 단순함 원칙 |

---

## 의존성 맵

```
Phase 1: 데이터 수집 + 기본 백테스팅
    |
    v
Phase 2: AI 전략 생성 엔진
    |
    v
Phase 3: Streamlit 대시보드 통합
    |
    v
Phase 4: 멀티 종목 병렬 처리 + 최적화
```

- Phase 2는 Phase 1의 데이터 파이프라인과 백테스팅 엔진에 의존
- Phase 3는 Phase 1, 2의 결과를 시각화하므로 반드시 후행
- Phase 4는 Phase 1-3의 단일 종목 파이프라인을 병렬로 확장

---

## Phase 1: 데이터 수집 및 기본 백테스팅 (Sprint 1-2)

### 목표
단일 종목에 대해 FinanceDataReader로 데이터를 가져오고, 기본 매매 전략으로 백테스팅을 실행하여 수익률을 계산한다.

### MoSCoW 우선순위
- **Must Have**: 종목 코드 검증, 데이터 수집, 기본 백테스팅 엔진
- **Should Have**: 수수료/세금 반영, 결과 CSV 저장
- **Could Have**: 분봉 데이터 지원
- **Won't Have (이번 Phase)**: UI, AI 연동

### 작업 목록

#### Sprint 1 (Week 1-2): 데이터 파이프라인 ✅ 완료 (2026-03-13)

- **[F-01-1] 프로젝트 초기 구조 생성**: main.py 진입점, requirements.txt, 기본 디렉토리 구조
  - `main.py` 생성 (CLI 진입점)
  - `requirements.txt` 생성 (FinanceDataReader, streamlit, anthropic)
  - `strategies/` 디렉토리 생성
  - `utils/` 디렉토리 생성
  - 복잡도: 낮음 (0.5일)

- **[F-01-2] 종목 코드 검증 모듈**: 6자리 숫자 검증, 콤마 구분 파싱
  - `utils/stock_code.py` - 종목 코드 파싱 및 검증 함수
  - 입력: `"005930, 000660, 035420"` -> 출력: `["005930", "000660", "035420"]`
  - 6자리 숫자가 아닌 경우 ValueError 발생
  - 빈 문자열, 공백, 중복 코드 처리
  - 복잡도: 낮음 (0.5일)

- **[F-01-3] FinanceDataReader 데이터 수집**: 종목별 일봉 데이터 수집 함수
  - `utils/data_fetcher.py` - FinanceDataReader 래핑 함수
  - 입력: 종목코드, 시작일, 종료일 -> 출력: pandas DataFrame (날짜, 시가, 고가, 저가, 종가, 거래량)
  - 네트워크 오류 시 재시도 로직 (최대 3회)
  - 데이터 없는 종목 코드 예외 처리
  - 복잡도: 중간 (1일)

#### Sprint 2 (Week 1-2 후반): 백테스팅 엔진

- **[F-01-4] 기본 백테스팅 엔진**: 단순 이동평균 교차 전략 기반 백테스팅
  - `engine/backtester.py` - 백테스팅 실행 클래스
  - 입력: DataFrame(가격 데이터), strategy 함수 -> 출력: 수익률, 거래 내역
  - 매수/매도 시그널 기반 포지션 관리
  - 수수료 0.015%, 세금 0.2% 반영 (한국 주식 기준)
  - 상하한가 30% 제한 검증
  - 복잡도: 중간 (2일)

- **[F-01-5] 기본 전략 템플릿**: 종목별 전략 파일의 기본 형태 정의
  - `strategies/base_strategy.py` - 전략 인터페이스 정의 (generate_signals 함수)
  - `strategies/strategy_default.py` - 기본 이동평균 교차 전략 구현
  - 전략 파일 형식 규약: `def generate_signals(df: pd.DataFrame) -> pd.Series` 반환
  - 복잡도: 중간 (1일)

- **[F-01-6] main.py CLI 통합**: 명령줄에서 단일 종목 백테스팅 실행
  - `python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31`
  - 결과 출력: 총 수익률, 최대 낙폭, 거래 횟수, 승률
  - 복잡도: 낮음 (0.5일)

### 완료 기준 (Definition of Done)
- `python main.py --codes 005930` 실행 시 삼성전자 백테스팅 결과가 콘솔에 출력됨
- 잘못된 종목 코드(예: `"ABC"`, `"12345"`) 입력 시 명확한 에러 메시지 출력
- FinanceDataReader로 최소 1년치 일봉 데이터 정상 수집 확인
- 백테스팅 결과에 수수료/세금이 반영된 수익률 포함
- 모든 함수에 한국어 docstring 포함

### 기술 고려사항
- FinanceDataReader는 네트워크 요청이므로 테스트 시 실제 API 호출 필요
- pandas DataFrame을 핵심 데이터 구조로 사용
- Karpathy 원칙: main.py에서 바로 실행 가능한 구조, 불필요한 추상화 금지
- 종목 코드 6자리 검증은 CLAUDE.md 필수 요구사항

### Playwright MCP 검증 시나리오
> Phase 1은 CLI 기반이므로 Playwright 검증 대상 아님. 대신 아래 CLI 검증 수행:

```
# CLI 검증
1. python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31
   -> 수익률, 거래 횟수 등 결과 출력 확인
2. python main.py --codes INVALID
   -> "종목 코드는 6자리 숫자여야 합니다" 에러 메시지 확인
3. python main.py --codes 005930,000660
   -> 2개 종목 순차 백테스팅 결과 확인
```

---

## Phase 2: AI 전략 생성 엔진 (Sprint 3-4) ✅ 완료 (2026-03-13)

### 목표
Claude API를 사용하여 종목별 변동성/패턴을 분석하고, 최적화된 매매 전략 코드를 자동 생성/수정하는 진화 루프를 구현한다.

### MoSCoW 우선순위
- **Must Have**: Claude API 연동, 전략 코드 생성, 종목별 전략 파일 관리
- **Should Have**: 이전 전략 대비 성과 비교, 진화 이력 저장
- **Could Have**: 프롬프트 튜닝 자동화
- **Won't Have (이번 Phase)**: 실시간 자동 진화, 복수 AI 모델 비교

### 작업 목록

#### Sprint 3 (Week 3-4 전반): AI 연동 및 전략 생성 ✅ 완료 (2026-03-13)

- **[F-02-1] Claude API 클라이언트**: Anthropic SDK를 사용한 코드 생성 요청
  - `ai/claude_client.py` - Claude API 래핑 클래스
  - API 키는 환경변수(`ANTHROPIC_API_KEY`)에서 로드
  - 프롬프트 템플릿: 종목코드, 변동성, 최근 수익률 정보를 포함
  - 응답에서 Python 코드 블록 추출 파싱
  - 복잡도: 중간 (1.5일)

- **[F-02-2] 종목 특성 분석 모듈**: 변동성, 추세, 거래량 패턴 계산
  - `utils/stock_analyzer.py` - 종목 특성 지표 계산
  - 20일 변동성(표준편차), 추세 방향(이동평균 기울기), 평균 거래량
  - AI 프롬프트에 포함할 종목 요약 텍스트 생성
  - 복잡도: 중간 (1일)

- **[F-02-3] 전략 코드 생성기**: AI 응답을 strategy_{code}.py로 저장
  - `ai/strategy_generator.py` - 전략 파일 동적 생성/업데이트
  - AI가 생성한 코드의 문법 검증 (`compile()` 사용)
  - `strategies/strategy_{code}.py` 파일로 저장
  - 이전 버전 백업 (`strategies/history/strategy_{code}_v{n}.py`)
  - 복잡도: 중간 (1.5일)

#### Sprint 4 (Week 3-4 후반): 진화 루프 ✅ 완료 (2026-03-13)

- **[F-02-4] 동적 전략 임포터**: 종목별 전략 파일을 런타임에 로드
  - `engine/strategy_loader.py` - importlib 기반 동적 모듈 로딩
  - 전략 파일이 없으면 기본 전략(strategy_default.py) 사용
  - 로딩 실패 시 이전 버전으로 폴백
  - 복잡도: 중간 (1일)

- **[F-02-5] 진화 루프 오케스트레이터**: 데이터 수집 -> 분석 -> AI 생성 -> 백테스팅 -> 비교 사이클
  - `engine/evolution.py` - 진화 루프 메인 로직
  - 1회 진화 사이클: (1) 현재 전략 백테스팅 -> (2) 종목 분석 -> (3) AI에 개선 요청 -> (4) 새 전략 백테스팅 -> (5) 성과 비교
  - 새 전략이 기존보다 수익률 높으면 채택, 아니면 롤백
  - 진화 이력 JSON 로그 저장 (`logs/evolution_{code}.json`)
  - 복잡도: 높음 (2.5일)

- **[F-02-6] main.py에 진화 모드 추가**: CLI에서 진화 루프 실행
  - `python main.py --codes 005930 --evolve --generations 5`
  - 각 세대별 수익률 변화 콘솔 출력
  - 복잡도: 낮음 (0.5일)

### 완료 기준 (Definition of Done)
- `python main.py --codes 005930 --evolve --generations 3` 실행 시 3세대 진화 완료
- `strategies/strategy_005930.py` 파일이 자동 생성됨
- 각 세대별 수익률이 콘솔에 출력됨 (개선 여부 표시)
- 진화 이력이 `logs/evolution_005930.json`에 저장됨
- AI가 생성한 코드에 문법 오류가 있으면 자동 폴백 처리됨
- API 키 미설정 시 명확한 안내 메시지 출력

### 기술 고려사항
- Claude API 호출 비용 관리: 프롬프트 최적화로 토큰 절약
- AI 생성 코드의 보안: `exec()` 대신 `importlib` 사용, 위험 모듈 임포트 차단
- 진화 루프에서 무한 루프 방지: 최대 세대 수 제한
- Karpathy 원칙: 진화 로직을 한 파일에 집중, 과도한 디자인 패턴 지양

### Playwright MCP 검증 시나리오
> Phase 2는 CLI 기반이므로 Playwright 검증 대상 아님. 대신 아래 CLI 검증 수행:

```
# CLI 검증
1. python main.py --codes 005930 --evolve --generations 3
   -> 3세대 진화 과정 로그 출력 확인
   -> strategies/strategy_005930.py 파일 생성 확인
2. ls strategies/history/
   -> strategy_005930_v1.py, v2.py 등 이력 파일 존재 확인
3. cat logs/evolution_005930.json
   -> 세대별 수익률 기록 확인
```

---

## Phase 3: Streamlit 통합 대시보드 (Sprint 5-6) ✅ 완료 (2026-03-13)

### 목표
Streamlit 기반 웹 대시보드를 구축하여 종목 입력, 진화 실행, 코드 Diff 뷰, 수익률 차트, AI 로그를 하나의 인터페이스로 통합한다.

### MoSCoW 우선순위
- **Must Have**: 종목 입력 Sidebar, 수익률 차트, 코드 Diff 뷰, AI 로그
- **Should Have**: 실시간 진화 진행 상태 표시, 종목별 탭 전환
- **Could Have**: 차트 인터랙션 (줌, 툴팁)
- **Won't Have (이번 Phase)**: 사용자 인증, 데이터 영속화 (DB)

### 작업 목록

#### Sprint 5 (Week 5-6 전반): 기본 UI 구조 ✅ 완료 (2026-03-13)

- **[F-03-1] Streamlit 앱 기본 레이아웃**: Sidebar + Main 영역 구성
  - `app.py` - Streamlit 진입점 (main.py와 별도)
  - Sidebar: 종목 코드 입력 텍스트 필드, "진화 시작" 버튼, 세대 수 슬라이더
  - Main: st.tabs()로 "수익률 차트", "코드 Diff", "AI 로그" 탭 구성
  - 복잡도: 중간 (1일)

- **[F-03-2] 종목 입력 및 상태 관리**: Sidebar에서 종목 코드 입력 및 진화 상태 표시
  - Sidebar에 현재 진화 중인 종목 리스트 표시
  - 종목 코드 검증 결과 실시간 피드백 (유효/무효)
  - st.session_state로 앱 상태 관리
  - 복잡도: 중간 (1일)

- **[F-03-3] 수익률 차트 탭**: 종목별 백테스팅 수익률 시각화
  - 누적 수익률 라인 차트 (세대별 비교)
  - 매수/매도 포인트 마커 표시
  - st.plotly_chart 또는 st.line_chart 사용
  - 복잡도: 중간 (1.5일)

#### Sprint 6 (Week 5-6 후반): Diff 뷰 및 AI 로그 ✅ 완료 (2026-03-13)

- **[F-03-4] 코드 Diff 뷰 탭**: 이전 전략 vs 현재 전략 코드 비교
  - difflib를 사용한 HTML Diff 생성
  - st.components.v1.html로 Diff 렌더링
  - 세대 선택 드롭다운 (v1 vs v2, v2 vs v3 등)
  - 복잡도: 중간 (1.5일)

- **[F-03-5] AI 로그 탭**: Claude의 추론 과정 실시간 표시
  - 진화 루프 실행 시 AI 프롬프트/응답 로그 표시
  - st.expander로 각 세대별 AI 사고 과정 접기/펼치기
  - 로그 자동 스크롤 (최신 내용이 위로)
  - 복잡도: 중간 (1일)

- **[F-03-6] 진화 실행 통합**: UI에서 진화 루프 실행 연결
  - "진화 시작" 버튼 클릭 -> engine/evolution.py 호출
  - st.progress로 진행 상태 표시
  - 진화 완료 후 차트/Diff/로그 자동 갱신
  - 복잡도: 높음 (2일)

### 완료 기준 (Definition of Done)
- `streamlit run app.py` 실행 후 localhost:8501에서 대시보드 접속 가능
- Sidebar에서 종목 코드 입력 후 "진화 시작" 클릭 시 진화 루프 실행됨
- 수익률 차트에 세대별 수익률 곡선이 표시됨
- 코드 Diff 탭에서 이전/현재 전략 코드 차이를 확인할 수 있음
- AI 로그 탭에서 Claude의 전략 생성 추론 과정을 읽을 수 있음
- 잘못된 종목 코드 입력 시 UI에서 에러 피드백 표시

### 기술 고려사항
- Streamlit의 재실행 모델 이해: 버튼 클릭 시 전체 스크립트 재실행됨
- st.session_state를 활용한 상태 유지 필수
- 진화 루프가 오래 걸리므로 비동기 처리 또는 프로그레스 바 필요
- Karpathy 원칙: Streamlit 내장 위젯 최대 활용, 커스텀 컴포넌트 최소화

### Playwright MCP 검증 시나리오
> `streamlit run app.py` 실행 후 아래 순서로 검증

**Sidebar 종목 입력 검증:**
1. `browser_navigate` -> `http://localhost:8501` 접속
2. `browser_snapshot` -> Sidebar에 종목 코드 입력 필드, "진화 시작" 버튼, 세대 수 슬라이더 존재 확인
3. `browser_type` -> 종목 코드 입력 필드에 `005930` 입력
4. `browser_snapshot` -> 입력값 반영 확인

**잘못된 종목 코드 검증:**
1. `browser_type` -> 종목 코드 입력 필드에 `ABC` 입력
2. `browser_click` -> "진화 시작" 버튼 클릭
3. `browser_snapshot` -> 에러 메시지 ("종목 코드는 6자리 숫자여야 합니다") 표시 확인

**수익률 차트 탭 검증:**
1. `browser_click` -> "수익률 차트" 탭 클릭
2. `browser_snapshot` -> 차트 영역 렌더링 확인
3. `browser_console_messages(level: "error")` -> 콘솔 에러 없음 확인

**코드 Diff 탭 검증:**
1. `browser_click` -> "코드 Diff" 탭 클릭
2. `browser_snapshot` -> Diff 뷰 렌더링 확인 (추가/삭제 라인 색상 구분)

**AI 로그 탭 검증:**
1. `browser_click` -> "AI 로그" 탭 클릭
2. `browser_snapshot` -> 세대별 AI 추론 로그 표시 확인

**공통 검증:**
- `browser_console_messages(level: "error")` -> 콘솔 에러 없음 확인
- `browser_network_requests` -> API 호출 성공(2xx) 확인

---

## Phase 4: 멀티 종목 병렬 처리 및 최적화 (Sprint 7-8) ✅ 완료 (2026-03-13)

### 목표
복수 종목 동시 진화 실행, 종목 간 성과 비교, 전체 시스템 안정성 향상 및 최적화를 수행한다.

### MoSCoW 우선순위
- **Must Have**: 복수 종목 순차 처리, 종목별 탭 분리, 종목 선택 UI
- **Should Have**: 병렬 처리 (concurrent.futures), 종목 간 성과 비교 테이블
- **Could Have**: 포트폴리오 수준 수익률 합산
- **Won't Have (이번 Phase)**: 실시간 매매 연동, 알림 시스템

### 작업 목록

#### Sprint 7 (Week 7-8 전반): 멀티 종목 처리 ✅ 완료 (2026-03-13)

- **[F-01-7] 멀티 종목 순차/병렬 백테스팅**: 복수 종목을 한 번에 처리
  - `engine/multi_runner.py` - 멀티 종목 실행 오케스트레이터
  - 순차 모드: for 루프로 종목별 진화 실행
  - 병렬 모드: `concurrent.futures.ThreadPoolExecutor` 사용
  - 종목별 결과를 딕셔너리로 수집
  - 복잡도: 중간 (1.5일)

- **[F-03-7] 종목별 탭 분리**: 대시보드에서 종목별 결과 분리 표시
  - 입력된 종목 수만큼 동적 탭 생성
  - 각 탭에 해당 종목의 수익률 차트, 코드 Diff, AI 로그 포함
  - 종목 리스트 Sidebar에 진행 상태 표시 (진화 중/완료/실패)
  - 복잡도: 중간 (1.5일)

- **[F-03-8] 종목 간 성과 비교 테이블**: 전 종목 백테스팅 결과 요약
  - 메인 페이지에 전체 종목 성과 비교 테이블
  - 컬럼: 종목코드, 종목명, 수익률, 최대낙폭, 거래횟수, 승률, 현재 세대
  - 수익률 기준 정렬 기능
  - 복잡도: 중간 (1일)

#### Sprint 8 (Week 7-8 후반): 안정화 및 최적화 ✅ 완료 (2026-03-13)

- **[공통] 에러 핸들링 강화**: 전체 시스템 안정성 향상
  - 네트워크 오류 시 재시도 및 사용자 알림
  - AI 생성 코드 실행 실패 시 안전한 폴백
  - 메모리 사용량 모니터링 (대량 종목 처리 시)
  - 복잡도: 중간 (1.5일)

- **[공통] 데모 모드 구현**: API 키 없이 체험 가능한 모드
  - 미리 저장된 데이터와 전략으로 대시보드 데모
  - `python main.py --demo` 또는 `streamlit run app.py` 시 자동 감지
  - 복잡도: 중간 (1일)

- **[공통] 코드 정리 및 문서화**: 최종 정리
  - 전체 코드 한국어 docstring 확인
  - README.md에 설치/실행 가이드 작성
  - 설정값 상수화 (수수료율, 세금율, 기본 기간 등)
  - 복잡도: 낮음 (1일)

### 완료 기준 (Definition of Done)
- `python main.py --codes 005930,000660,035420 --evolve --generations 3` 실행 시 3개 종목 모두 진화 완료
- 대시보드에서 종목별 탭 전환하여 각 종목 결과 확인 가능
- 성과 비교 테이블에 전 종목 결과 요약 표시
- 한 종목 실패 시 나머지 종목 진화에 영향 없음
- 데모 모드에서 API 키 없이 대시보드 체험 가능
- README.md에 설치/실행 방법이 문서화됨

### 기술 고려사항
- ThreadPoolExecutor 사용 시 FinanceDataReader API 호출 rate limit 주의
- 종목 수가 많아질수록 메모리 사용량 증가 - 결과를 파일로 저장하고 필요 시 로드
- Streamlit 동적 탭 생성 시 st.session_state 관리 복잡도 증가
- Karpathy 원칙: 병렬 처리는 순차 처리가 정상 동작한 후에 추가

### Playwright MCP 검증 시나리오
> `streamlit run app.py` 실행 후 아래 순서로 검증

**멀티 종목 입력 검증:**
1. `browser_navigate` -> `http://localhost:8501` 접속
2. `browser_type` -> 종목 코드 입력 필드에 `005930, 000660, 035420` 입력
3. `browser_click` -> "진화 시작" 버튼 클릭
4. `browser_wait_for` -> "진화 완료" 또는 진행 상태 텍스트 대기
5. `browser_snapshot` -> 종목별 탭 생성 확인

**종목별 탭 전환 검증:**
1. `browser_click` -> "005930" 탭 클릭
2. `browser_snapshot` -> 삼성전자 수익률 차트 표시 확인
3. `browser_click` -> "000660" 탭 클릭
4. `browser_snapshot` -> SK하이닉스 수익률 차트 표시 확인

**성과 비교 테이블 검증:**
1. `browser_snapshot` -> 전 종목 비교 테이블 존재 확인
2. 테이블에 종목코드, 수익률, 최대낙폭 컬럼 확인

**데모 모드 검증:**
1. `browser_navigate` -> `http://localhost:8501` 접속 (API 키 미설정 상태)
2. `browser_snapshot` -> 데모 모드 안내 또는 샘플 데이터 표시 확인

**공통 검증:**
- `browser_console_messages(level: "error")` -> 콘솔 에러 없음 확인
- `browser_network_requests` -> API 호출 성공(2xx) 확인

---

## 리스크 및 완화 전략

| 리스크 | 영향도 | 발생 가능성 | 완화 전략 |
|--------|--------|-------------|-----------|
| FinanceDataReader API 변경/장애 | 높음 | 중간 | 데이터 캐싱, 로컬 CSV 폴백 |
| Claude API 비용 초과 | 중간 | 중간 | 세대당 프롬프트 토큰 제한, 데모 모드 구현 |
| AI 생성 코드에 런타임 오류 | 높음 | 높음 | compile() 사전 검증, importlib 격리 로딩, 이전 버전 폴백 |
| Streamlit 재실행 모델로 인한 상태 손실 | 중간 | 중간 | st.session_state 철저히 활용, 중간 결과 파일 저장 |
| 대량 종목 처리 시 메모리 부족 | 중간 | 낮음 | 종목 수 상한 설정 (최대 10개), 결과를 파일로 저장 |

---

## 마일스톤

| 마일스톤 | 시점 | 산출물 | 비고 |
|----------|------|--------|------|
| M1: 데이터 파이프라인 완성 | Phase 1 완료 (2주차) | CLI로 단일 종목 백테스팅 실행 가능 | MVP 기반 |
| M2: AI 진화 엔진 완성 | Phase 2 완료 (4주차) | CLI로 종목별 AI 전략 자동 생성 | 핵심 가치 구현 |
| M3: 대시보드 MVP | Phase 3 완료 (6주차) | Streamlit UI로 전체 기능 통합 | 사용자 데모 가능 |
| M4: 정식 릴리스 | Phase 4 완료 (8주차) | 멀티 종목 지원, 데모 모드 포함 | 완성판 |

---

## 향후 계획 (Backlog)

아래 항목들은 MVP 범위 밖이며, Phase 4 완료 후 우선순위에 따라 검토합니다.

- **실시간 데이터 연동**: 장중 분봉 데이터로 실시간 시그널 생성
- **백테스팅 고도화**: 슬리피지 모델링, 포지션 사이징, 리밸런싱 전략
- **포트폴리오 최적화**: 종목 간 상관관계 분석, 분산 투자 전략
- **알림 시스템**: 매매 시그널 발생 시 텔레그램/슬랙 알림
- **데이터베이스 도입**: SQLite/PostgreSQL로 결과 영속화
- **사용자 인증**: 멀티 사용자 환경 지원
- **A/B 테스팅**: 복수 AI 모델 (GPT vs Claude) 전략 비교
- **자동 스케줄링**: 매일 장 마감 후 자동 진화 실행 (cron)
- **모바일 대응**: 반응형 UI 또는 별도 모바일 뷰

---

## 기술 부채 관리

| Phase | 예상 기술 부채 | 해결 시점 |
|-------|---------------|-----------|
| Phase 1 | 테스트 코드 부재 | Phase 4 Sprint 8 |
| Phase 2 | AI 프롬프트 하드코딩 | Phase 4에서 설정 파일 분리 |
| Phase 3 | Streamlit 상태 관리 복잡도 | Phase 4에서 리팩토링 |
| Phase 4 | 통합 테스트 부족 | Backlog (향후 스프린트) |

---

## 프로젝트 디렉토리 구조 (최종 목표)

```
EvaluationStockTrader/
  main.py                          # CLI 진입점
  app.py                           # Streamlit 대시보드 진입점
  requirements.txt                 # 의존성 목록
  utils/
    stock_code.py                  # 종목 코드 검증/파싱
    data_fetcher.py                # FinanceDataReader 래핑
    stock_analyzer.py              # 종목 특성 분석
  engine/
    backtester.py                  # 백테스팅 엔진
    strategy_loader.py             # 동적 전략 임포터
    evolution.py                   # 진화 루프 오케스트레이터
    multi_runner.py                # 멀티 종목 실행기
  ai/
    claude_client.py               # Claude API 클라이언트
    strategy_generator.py          # 전략 코드 생성기
  strategies/
    base_strategy.py               # 전략 인터페이스
    strategy_default.py            # 기본 이동평균 전략
    strategy_{code}.py             # 종목별 AI 생성 전략 (동적)
    history/                       # 전략 버전 이력
  logs/
    evolution_{code}.json          # 종목별 진화 이력
  docs/
    PRD.md
    ROADMAP.md
```
