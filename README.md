# AI 퀀트 트레이더 — 한국 주식 자가 진화형 매매 전략 시스템

Claude AI가 한국 주식 종목별 최적 매매 전략을 자동으로 생성하고 진화시키는 퀀트 시스템입니다.

## 주요 기능

- FinanceDataReader 기반 한국 주식(KRX) 일봉 데이터 수집
- Claude AI가 종목 특성을 분석하여 전략 코드를 자동 생성
- 세대별 백테스팅으로 더 나은 전략을 자동 채택
- Streamlit 대시보드: 수익률 차트, 코드 Diff, AI 로그, 종목 간 비교
- 멀티 종목 순차/병렬 진화 지원
- API 키 없이 체험 가능한 데모 모드

## 설치

```bash
# Python 3.11 이상 권장
pip install -r requirements.txt
```

## 환경 설정

```bash
# Claude API 키 설정 (진화 모드 필수)
export ANTHROPIC_API_KEY='your-api-key-here'
```

## 사용 방법

### CLI 모드

```bash
# 단일 종목 백테스팅
python main.py --codes 005930

# 멀티 종목 백테스팅
python main.py --codes 005930,000660,035420

# AI 전략 진화 모드 (3세대)
python main.py --codes 005930 --evolve --generations 3

# 멀티 종목 진화 (3종목 × 3세대)
python main.py --codes 005930,000660,035420 --evolve --generations 3

# 병렬 처리 (멀티 종목 진화)
python main.py --codes 005930,000660,035420 --evolve --parallel

# 데모 모드 (API 키 불필요)
python main.py --demo
```

### 대시보드 모드

```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 접속

- API 키 미설정 시 데모 모드 자동 진입
- Sidebar에서 종목 코드 입력 후 "진화 시작" 클릭

## 프로젝트 구조

```
EvaluationStockTrader/
  main.py                # CLI 진입점
  app.py                 # Streamlit 대시보드
  requirements.txt
  demo/
    demo_data.py         # 데모 모드 샘플 데이터
  engine/
    backtester.py        # 백테스팅 엔진 (KRX 수수료/세금 반영)
    evolution.py         # AI 진화 루프
    multi_runner.py      # 멀티 종목 실행기
    strategy_loader.py   # 동적 전략 로더
  ai/
    claude_client.py     # Claude API 클라이언트
    strategy_generator.py
  utils/
    stock_code.py        # 6자리 종목 코드 검증
    data_fetcher.py      # FinanceDataReader 래핑
    stock_analyzer.py    # 종목 특성 분석
  strategies/
    strategy_default.py  # 기본 이동평균 교차 전략
    strategy_{code}.py   # AI 생성 종목별 전략 (동적)
    history/             # 전략 버전 이력
  logs/
    evolution_{code}.json
```

## 한국 주식 거래 비용 (KRX 기준)

| 항목 | 비율 |
|------|------|
| 매수 수수료 | 0.015% |
| 매도 수수료 | 0.015% |
| 매도 세금 | 0.20% |
| 상하한가 | ±30% |

## 주의사항

- 이 시스템은 교육/연구 목적으로 제작되었습니다.
- 실제 투자에 사용하기 전 충분한 검증을 권장합니다.
- Claude API 사용 비용이 발생합니다 (세대 수, 종목 수에 비례).
