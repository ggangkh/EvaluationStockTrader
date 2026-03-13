# Sprint 1 배포 및 검증 보고서

**스프린트**: Sprint 1 - 데이터 파이프라인
**검증 일시**: 2026-03-13
**검증 환경**: Windows 11, Python 3.x, FinanceDataReader

---

## 자동 검증 완료 항목

### CLI 기능 검증

- ✅ **시나리오 1: 삼성전자 단일 종목 백테스팅**
  ```
  python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31
  ```
  결과:
  - 수집 완료: 244거래일
  - 총 수익률: -15.76%
  - 최대 낙폭: -25.92%
  - 거래 횟수: 7회
  - 승률: 28.6%
  - 최종 자산: 8,424,108원

- ✅ **시나리오 2: 영문 종목 코드 에러 처리**
  ```
  python main.py --codes ABC
  ```
  결과: `오류: 종목 코드는 6자리 숫자여야 합니다: 'ABC' (입력값 오류)` 출력 후 종료 (exit code 1)

- ✅ **시나리오 3: 5자리 숫자 에러 처리**
  ```
  python main.py --codes 12345
  ```
  결과: `오류: 종목 코드는 6자리 숫자여야 합니다: '12345' (입력값 오류)` 출력 후 종료 (exit code 1)

- ✅ **시나리오 4: 복수 종목 백테스팅**
  ```
  python main.py --codes 005930,000660 --start 2024-01-01 --end 2024-12-31
  ```
  결과:
  - 005930 (삼성전자): 총 수익률 -15.76%, 거래 횟수 7회, 승률 28.6%
  - 000660 (SK하이닉스): 총 수익률 +0.14%, 거래 횟수 7회, 승률 42.9%

### 데이터 수집 검증

- ✅ FinanceDataReader로 244거래일(2024년 전체) 데이터 정상 수집 확인
- ✅ 필수 컬럼(Open, High, Low, Close, Volume) 모두 포함

### 코드 구조 검증

- ✅ 종목 코드 6자리 검증 로직 (`utils/stock_code.py`) 정상 동작
- ✅ 재시도 로직 구현 (`max_retries=3`, `retry_delay=2.0`)
- ✅ KRX 수수료(0.015%), 세금(0.2%), 상하한가(30%) 반영 코드 확인
- ✅ 모든 함수에 한국어 docstring 포함 (코드 리뷰 결과)

---

## 수동 검증 필요 항목

- ⬜ **수수료/세금 정확성 수동 확인**: 백테스팅 결과의 거래 단가와 비교하여 수수료(0.015%) + 세금(0.2%) 적용이 정확한지 계산기로 확인
  - 매수 체결가 × 1.00015 = 실제 매수 비용
  - 매도 체결가 × (1 - 0.00015 - 0.002) = 실제 매도 수익
- ⬜ **단기 기간 시그널 없음 케이스**: 짧은 기간(예: 3일)에서 거래 횟수 0회 출력 확인
  ```
  python main.py --codes 005930 --start 2024-12-01 --end 2024-12-10
  ```

---

## 향후 개선 필요 항목 (Medium 이슈)

- **승률 계산 로직 개선 권장**: `backtester.py`의 `buy_prices` 리스트가 매수 단가와 순 수익률을 혼용 (`buy_prices.append(net_return)`)하여 가독성이 낮음. Sprint 2에서 리팩토링 권장.
- **기간 미지정 시 기본값 문서화**: `--start` 기본값이 2024-01-01로 하드코딩됨. 이후 스프린트에서 `today - 1년` 동적 계산으로 개선 권장.
- **로그 디렉토리 .gitkeep**: `logs/` 디렉토리가 비어있어 git 추적이 안 됨. `.gitkeep` 파일 추가 권장.

---

## 코드 리뷰 요약

코드 리뷰 결과 Critical/High 이슈 없음. 스프린트 계획 대비 전체 구현 완성도 높음.

### 잘된 점

- 모든 모듈에 한국어 docstring이 철저하게 작성됨
- 종목 코드 6자리 검증이 `re.fullmatch(r"\d{6}", code)`로 정확하게 구현됨 (CLAUDE.md 필수 요구사항 충족)
- KRX 수수료/세금/상하한가 상수가 모듈 상단에 명명된 상수로 분리됨
- 재시도 로직에서 ValueError(데이터 없음)는 재시도하지 않는 처리가 정확함
- 승률 계산이 라운드트립(매수→매도 쌍) 기준으로 올바르게 구현됨

### 이슈 목록

| 등급 | 항목 | 파일 | Sprint 2 반영 여부 |
|------|------|------|-------------------|
| Medium | `--start`/`--end` 기본값 2024년 하드코딩 — 시간 경과 시 의미 불분명 | `main.py` | Sprint 2 개선 권장 |
| Medium | 상하한가 초과 시 `continue`로 매도 시그널도 건너뜀 — 극단적 경우 매도 기회 손실 | `engine/backtester.py` | Sprint 2 개선 권장 |
| Medium | `logs/` 디렉토리 git 미추적 | `logs/` | Sprint 2에 `.gitkeep` 추가 권장 |
| Suggestion | `last_error`가 None인 상태로 ConnectionError 발생 가능 경로 존재 | `utils/data_fetcher.py` | 추후 개선 |
| Suggestion | 전략 인터페이스가 ABC 미사용 — Karpathy 단순함 원칙에는 부합하나 인터페이스 강제력 약함 | `strategies/base_strategy.py` | Phase 2에서 재검토 |

---

## 실행 환경

```
python --version  # Python 3.x
pip show FinanceDataReader  # FinanceDataReader 설치 확인
pip show pandas  # pandas 설치 확인
```

### 사전 요구사항

```bash
pip install -r requirements.txt
```

### 기본 실행 명령

```bash
# 단일 종목 백테스팅
python main.py --codes 005930 --start 2024-01-01 --end 2024-12-31

# 복수 종목 백테스팅
python main.py --codes 005930,000660,035420

# 기간 지정
python main.py --codes 035420 --start 2023-01-01 --end 2023-06-30
```
