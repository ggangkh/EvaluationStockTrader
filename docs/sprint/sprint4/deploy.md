# Sprint 4 배포 및 검증 체크리스트

> 작성일: 2026-03-13
> 브랜치: sprint4 → main

---

## 자동 검증 완료 항목

다음 항목은 sprint-close 시점에 자동으로 확인된 구현 결과입니다.

- ✅ `engine/multi_runner.py` 생성 및 모듈 구조 검증 통과
- ✅ `python -m engine.multi_runner` — 멀티 러너 임포트 및 `__main__` 블록 실행 확인
- ✅ `python main.py --codes 005930,000660` — 2개 종목 순차 백테스팅 완료 (에러 없음)
- ✅ `python -c "import ast; ast.parse(open('app.py').read())"` — app.py 문법 오류 없음
- ✅ `demo/demo_data.py` — 샘플 데이터 생성기 파일 존재 확인
- ✅ `demo/__init__.py` — demo 패키지 초기화 파일 존재 확인
- ✅ `README.md` — 설치/실행 가이드 문서화 완료
- ✅ `.gitignore` — 업데이트 완료

---

## 수동 검증 필요 항목

아래 항목은 로컬 환경에서 직접 수행해야 합니다.

### 환경 준비

```bash
# 의존성 설치
pip install -r requirements.txt

# Streamlit 대시보드 실행
streamlit run app.py
```

### UI 검증 (streamlit run app.py 실행 후)

- ⬜ `http://localhost:8501` 접속 — 대시보드 정상 로드 확인
- ⬜ ANTHROPIC_API_KEY 미설정 상태에서 **데모 모드 배너** 표시 확인
  - 배너 문구: "ANTHROPIC_API_KEY가 설정되지 않아 데모 모드로 실행 중입니다."
- ⬜ "데모 데이터 불러오기" 버튼 클릭 후 종목별 탭(005930, 000660, 035420) 생성 확인
- ⬜ 각 종목 탭 클릭 시 수익률 차트 / 코드 Diff / AI 로그 내부 탭 정상 표시 확인
- ⬜ 메인 영역 상단 **전 종목 성과 비교 테이블** 표시 확인
  - 컬럼: 종목코드, 최고수익률(%), 최대낙폭(%), 총거래횟수, 최고승률(%), 채택세대수, 상태
  - 수익률 내림차순 정렬 확인

### AI 진화 모드 검증 (ANTHROPIC_API_KEY 설정 후)

```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

- ⬜ `python main.py --codes 005930,000660 --evolve --generations 3` — 2개 종목 순차 진화 완료 확인
- ⬜ `python main.py --codes 005930,000660 --evolve --generations 2 --parallel` — 병렬 모드 실행 확인
- ⬜ 진화 완료 후 `strategies/strategy_005930.py` 파일 생성 확인
- ⬜ 진화 완료 후 `logs/evolution_005930.json` 파일 생성 확인
- ⬜ 잘못된 종목 코드 입력 시 에러 메시지 확인: `python main.py --codes ABCDEF`

### 데모 모드 CLI 검증

- ⬜ `python main.py --demo` — 데모 모드 샘플 결과 출력 확인
  - 출력 예: `[데모 모드] API 키 없이 샘플 데이터로 실행합니다.`
  - 3개 데모 종목(005930, 000660, 035420) 진화 결과 표시 확인

### 에러 핸들링 검증

- ⬜ 네트워크 단절 상태에서 `python main.py --codes 005930` 실행 시 재시도 로그 출력 확인
  - 예: `[005930] 데이터 수집 실패 (시도 1/3), 2초 후 재시도...`
- ⬜ 존재하지 않는 종목 코드 입력 시 ValueError 처리 확인: `python main.py --codes 999999`

---

## 참고: 배포 환경 요구사항

| 항목 | 요구사항 |
|------|----------|
| Python | 3.11 이상 |
| ANTHROPIC_API_KEY | 진화 모드 필수 (데모 모드 불필요) |
| 네트워크 | FinanceDataReader KRX 데이터 수집용 인터넷 연결 |
| 메모리 | 종목 10개 동시 처리 시 최소 2GB 권장 |

---

## 검증 완료 서명

- 자동 검증 실행일: 2026-03-13
- 수동 검증 담당: 사용자 직접 수행
