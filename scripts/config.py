"""
주식 거래량 데이터 자동 통합 솔루션 - 설정 파일
"""

import os
from pathlib import Path

# 프로젝트 루트 경로
PROJECT_ROOT = Path(__file__).parent.parent

# 입출력 폴더 경로
INBOX_DIR = PROJECT_ROOT / "inbox"
PROCESSED_DIR = INBOX_DIR / "processed"
MASTER_DIR = PROJECT_ROOT / "master"
LOGS_DIR = PROJECT_ROOT / "logs"

# 마스터 파일명
MASTER_FILENAME = "stock_master.xlsx"
MASTER_FILE_PATH = MASTER_DIR / MASTER_FILENAME

# 로그 설정
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Excel 처리 설정
# 자동 감지할 종목코드 칼럼 가능명 (첫 번째로 매칭되는 것 사용)
STOCK_CODE_COLUMN_NAMES = [
    "종목코드", "stock_code", "code", "ticker", "symbol",
    "종목 코드", "STOCK_CODE"
]

# 자동 감지할 거래량 칼럼 (이들을 포함한 모든 칼럼 유지)
VOLUME_COLUMN_PATTERNS = [
    "거래량", "volume", "거래", "매수", "매도",
    "외국인", "기관", "개인", "주체"
]

# 처리된 파일 인식 마크 (파일명에 .processed 추가)
PROCESSED_FILE_MARKER = ".processed"

# 오류 발생 시 처리 방식
# True: 오류가 있어도 계속 진행, False: 오류 시 중단
CONTINUE_ON_ERROR = True

# 자동 감지 안 될 경우 수동 설정 (선택사항)
# MANUAL_STOCK_CODE_COLUMN = "종목코드"  # None이면 자동 감지
MANUAL_STOCK_CODE_COLUMN = None
