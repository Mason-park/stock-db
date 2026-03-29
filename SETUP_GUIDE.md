# 🚀 주식 거래량 데이터 자동 통합 솔루션 - 설치 및 설정 가이드

## 📦 설치 완료된 항목

### ✅ 프로젝트 구조
```
stock-db/
├── inbox/              # 📥 일일 거래량 데이터 파일 저장 폴더
│   └── processed/      # ✔️ 처리 완료된 파일 자동 보관
├── master/             # 📊 마스터 파일 저장 폴더
│   └── stock_master.xlsx  # 통합된 마스터 파일
├── scripts/            # 🔧 자동화 스크립트
│   ├── merge_daily_data.py    # 핵심 데이터 병합 스크립트
│   ├── config.py              # 설정 파일
│   ├── setup_cron.sh          # Cron 자동 설정 스크립트
│   └── requirements.txt        # Python 의존성
├── logs/               # 📝 실행 로그
├── README.md           # 상세 문서
└── .gitignore          # Git 제외 파일
```

### ✅ 설치된 Python 라이브러리
- ✔️ pandas (2.3.3)
- ✔️ openpyxl (3.1.5)
- ✔️ python-dateutil (2.9.0)

## 🎯 다음 단계 (초기 설정 - 1회만 필요)

### 1️⃣ Cron 자동 설정 (권장)

**매우 간단합니다!** 다음 명령 하나로 모든 설정이 완료됩니다:

```bash
bash /Users/masonpark/workspace/stock-db/scripts/setup_cron.sh
```

**설정 내용:**
- ✅ 매일 09:00에 자동으로 데이터 병합 실행
- ✅ Python 경로 자동 감지
- ✅ Cron 작업 자동 등록

### 2️⃣ 수동 Cron 설정 (선택사항)

자동 설정을 원하지 않으면 직접 설정할 수 있습니다:

```bash
crontab -e
```

다음 라인을 추가하세요:
```
0 9 * * * /usr/bin/python3 /Users/masonpark/workspace/stock-db/scripts/merge_daily_data.py
```

**다른 시간에 실행하고 싶으신가요?**
- `0 8 * * *` : 매일 08:00
- `0 14 * * *` : 매일 14:00
- `0 9 * * 1-5` : 평일만 09:00
- `*/30 * * * *` : 30분마다

## 📋 사용 방법

설정 완료 후는 **매우 간단합니다:**

### 기본 사용 흐름

```
1. 거래량 데이터 파일(Excel) 다운로드
   ↓
2. inbox/ 폴더에 저장
   └─ 예: /Users/masonpark/workspace/stock-db/inbox/2026-03-29.xlsx
   ↓
3. (자동) Cron이 지정된 시간에 실행
   ↓
4. (자동) master/stock_master.xlsx가 자동으로 업데이트
   ↓
5. (자동) 처리된 파일은 inbox/processed/ 폴더로 자동 이동
   ↓
6. (자동) 실행 로그는 logs/ 폴더에 기록
```

**사용자가 해야 할 일:** `inbox` 폴더에 파일만 저장하면 끝! ✨

## 📂 폴더별 용도

### inbox/ 폴더
- **목적**: 일일 거래량 데이터 저장
- **저장 방법**: 거래소/증권사에서 다운로드한 Excel 파일을 여기에 저장
- **파일명 형식** (권장):
  - `2026-03-28.xlsx`
  - `20260328.xlsx`
  - `stock_data_2026-03-28.xlsx`

### master/ 폴더
- **목적**: 통합 데이터 저장
- **파일**: `stock_master.xlsx`
  - 모든 종목의 거래량 데이터 누적
  - 매일 자동으로 업데이트
  - 이전 버전 자동 백업 생성

### logs/ 폴더
- **목적**: 실행 로그 저장
- **파일**: `merge_YYYYMMDD.log`
  - 스크립트 실행 결과 기록
  - 문제 발생 시 여기서 원인 확인 가능
  - 매일 새로운 로그 파일 생성

## ✅ 정상 작동 확인

### 테스트 1: 스크립트 수동 실행

초기 설정 후, 스크립트가 정상 작동하는지 확인할 수 있습니다:

```bash
python3 /Users/masonpark/workspace/stock-db/scripts/merge_daily_data.py
```

**예상 출력:**
```
2026-03-29 00:03:46 - INFO - ============================================================
2026-03-29 00:03:46 - INFO - 주식 거래량 데이터 통합 시작
2026-03-29 00:03:46 - INFO - ============================================================
2026-03-29 00:03:46 - INFO - 처리할 파일 없음
2026-03-29 00:03:46 - INFO - ============================================================
2026-03-29 00:03:46 - INFO - 주식 거래량 데이터 통합 완료
2026-03-29 00:03:46 - INFO - ============================================================
```

### 테스트 2: Cron 작업 확인

```bash
crontab -l | grep merge_daily_data
```

**예상 출력:**
```
0 9 * * * /usr/bin/python3 /Users/masonpark/workspace/stock-db/scripts/merge_daily_data.py
```

## 📝 로그 확인

### 최신 로그 보기

```bash
tail -f /Users/masonpark/workspace/stock-db/logs/merge_*.log
```

### 특정 날짜 로그 보기

```bash
cat /Users/masonpark/workspace/stock-db/logs/merge_20260328.log
```

### 로그 내용 예시

```
2026-03-28 09:00:15 - INFO - ============================================================
2026-03-28 09:00:15 - INFO - 주식 거래량 데이터 통합 시작
2026-03-28 09:00:15 - INFO - ============================================================
2026-03-28 09:00:15 - INFO - 처리할 파일: 1개
2026-03-28 09:00:15 - INFO - --- 파일 처리: 2026-03-28.xlsx ---
2026-03-28 09:00:15 - INFO - 파일 읽음: 2026-03-28.xlsx (행: 100)
2026-03-28 09:00:15 - INFO - 종목코드 칼럼 자동 감지: 종목코드
2026-03-28 09:00:15 - INFO - 새 마스터 파일 생성 (행: 100)
2026-03-28 09:00:16 - INFO - 처리 완료 파일 이동: 2026-03-28.processed.xlsx
2026-03-28 09:00:16 - INFO - 마스터 파일 저장: stock_master.xlsx
2026-03-28 09:00:16 - INFO - ============================================================
2026-03-28 09:00:16 - INFO - 주식 거래량 데이터 통합 완료
2026-03-28 09:00:16 - INFO - ============================================================
```

## 🔧 고급 설정 (필요시)

### Excel 파일의 칼럼명이 다를 경우

`scripts/config.py`에서 칼럼명을 수동으로 지정할 수 있습니다:

```python
# 수동 설정 (자동 감지 해제)
MANUAL_STOCK_CODE_COLUMN = "종목코드"  # 정확한 칼럼명 입력

# 거래량 칼럼 패턴 추가
STOCK_CODE_COLUMN_NAMES = [
    "종목코드", "stock_code", "code", "ticker", "symbol",
    "custom_code"  # 추가된 칼럼명
]
```

### 오류 시 처리 방식 변경

```python
# True: 오류가 있어도 계속 진행 (권장)
# False: 오류 시 중단
CONTINUE_ON_ERROR = True
```

## 🆘 문제 해결

### Q: Cron이 실행되지 않습니다.

```bash
# Python 경로 확인
which python3

# 로그 확인 (권한 필요)
log stream --predicate 'process == "cron"' --level debug

# Cron 작업 목록 확인
crontab -l
```

### Q: "종목코드 칼럼을 찾을 수 없음" 오류

**해결책:**
1. Excel 파일의 첫 번째 칼럼명 확인
2. `config.py`의 `STOCK_CODE_COLUMN_NAMES`에 추가
3. 또는 `MANUAL_STOCK_CODE_COLUMN` 설정

### Q: 파일이 처리되지 않습니다.

**확인사항:**
- inbox/ 폴더에 파일이 있는지 확인
- 파일 확장자가 .xlsx 또는 .xls인지 확인
- logs/merge_YYYYMMDD.log에서 오류 확인
- 수동으로 스크립트 실행하여 테스트

```bash
python3 /Users/masonpark/workspace/stock-db/scripts/merge_daily_data.py
```

### Q: 마스터 파일의 데이터가 잘못되었습니다.

**복구 방법:**
1. master/ 폴더에서 `stock_master_backup_*.xlsx` 파일 확인
2. 가장 최신의 백업 파일을 `stock_master.xlsx`로 이름 변경
3. 문제가 있던 파일을 inbox/processed/ 폴더에서 inbox/로 옮김
4. 스크립트 다시 실행

## 📞 추가 정보

더 자세한 정보는 **README.md**를 참고하세요:

```bash
cat /Users/masonpark/workspace/stock-db/README.md
```

## 🎉 완성!

모든 설정이 완료되었습니다!

**다음과 같이 작동합니다:**
1. ✅ 매일 정해진 시간에 자동 실행
2. ✅ inbox/ 폴더의 새 파일 자동 감지
3. ✅ 데이터 자동 병합
4. ✅ master/stock_master.xlsx 자동 업데이트
5. ✅ 처리된 파일 자동 정리
6. ✅ 모든 작업 로깅

**이제 inbox에 파일만 저장하면 끝입니다!** 🎊
