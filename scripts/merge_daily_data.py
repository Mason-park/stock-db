#!/usr/bin/env python3
"""
주식 거래량 데이터 자동 통합 솔루션
일일 거래량 데이터 파일을 마스터 파일로 자동 통합
"""

import logging
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import openpyxl
from openpyxl.utils.dataframe import dataframe_to_rows

# 설정 파일 임포트
from config import (
    INBOX_DIR, PROCESSED_DIR, MASTER_DIR, LOGS_DIR, MASTER_FILE_PATH,
    STOCK_CODE_COLUMN_NAMES, VOLUME_COLUMN_PATTERNS,
    LOG_LEVEL, LOG_FORMAT, LOG_DATE_FORMAT, PROCESSED_FILE_MARKER,
    CONTINUE_ON_ERROR, MANUAL_STOCK_CODE_COLUMN
)


class StockDataMerger:
    """주식 거래량 데이터 통합 클래스"""

    def __init__(self):
        self.setup_logging()
        self.logger = logging.getLogger(__name__)

    def setup_logging(self):
        """로깅 설정"""
        LOGS_DIR.mkdir(parents=True, exist_ok=True)

        log_file = LOGS_DIR / f"merge_{datetime.now().strftime('%Y%m%d')}.log"

        formatter = logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT)

        # 파일 핸들러
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(LOG_LEVEL)
        file_handler.setFormatter(formatter)

        # 콘솔 핸들러
        console_handler = logging.StreamHandler()
        console_handler.setLevel(LOG_LEVEL)
        console_handler.setFormatter(formatter)

        # 루트 로거 설정
        logger = logging.getLogger(__name__)
        logger.setLevel(LOG_LEVEL)
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    def get_excel_files(self):
        """처리되지 않은 Excel 파일 목록 반환"""
        INBOX_DIR.mkdir(parents=True, exist_ok=True)
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

        excel_files = list(INBOX_DIR.glob("*.xlsx")) + list(INBOX_DIR.glob("*.xls"))
        # processed 폴더의 파일 제외
        excel_files = [f for f in excel_files if not f.parent.name == "processed"]

        return sorted(excel_files)

    def detect_stock_code_column(self, df):
        """데이터프레임에서 종목코드 칼럼 자동 감지"""
        if MANUAL_STOCK_CODE_COLUMN:
            if MANUAL_STOCK_CODE_COLUMN in df.columns:
                return MANUAL_STOCK_CODE_COLUMN
            self.logger.warning(f"수동 설정한 칼럼 '{MANUAL_STOCK_CODE_COLUMN}'을 찾을 수 없음")

        # 설정된 칼럼명으로 자동 감지
        for col_name in STOCK_CODE_COLUMN_NAMES:
            if col_name in df.columns:
                self.logger.info(f"종목코드 칼럼 자동 감지: {col_name}")
                return col_name

        # 감지 실패 시 첫 번째 칼럼 사용
        if len(df.columns) > 0:
            self.logger.warning(f"종목코드 칼럼 자동 감지 실패. 첫 번째 칼럼 사용: {df.columns[0]}")
            return df.columns[0]

        raise ValueError("데이터프레임이 비어있음")

    def detect_volume_columns(self, df):
        """거래량 관련 칼럼 자동 감지"""
        volume_cols = []

        for col in df.columns:
            col_lower = str(col).lower()
            for pattern in VOLUME_COLUMN_PATTERNS:
                if pattern.lower() in col_lower:
                    volume_cols.append(col)
                    break

        if volume_cols:
            self.logger.info(f"거래량 칼럼 자동 감지: {volume_cols}")
            return volume_cols

        # 감지 실패 시 모든 숫자 칼럼 사용
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        if numeric_cols:
            self.logger.warning(f"거래량 패턴 매칭 실패. 숫자 칼럼 사용: {numeric_cols}")
            return numeric_cols

        self.logger.warning("숫자 칼럼을 찾을 수 없음. 종목코드를 제외한 모든 칼럼 사용")
        return [col for col in df.columns if col != self.detect_stock_code_column(df)]

    def read_daily_file(self, file_path):
        """일일 데이터 파일 읽기"""
        try:
            df = pd.read_excel(file_path, engine='openpyxl')
            self.logger.info(f"파일 읽음: {file_path.name} (행: {len(df)})")
            return df
        except Exception as e:
            self.logger.error(f"파일 읽기 실패: {file_path.name} - {str(e)}")
            if not CONTINUE_ON_ERROR:
                raise
            return None

    def load_master_file(self):
        """마스터 파일 로드 (없으면 None 반환)"""
        if MASTER_FILE_PATH.exists():
            try:
                df = pd.read_excel(MASTER_FILE_PATH, sheet_name='종목별_데이터', engine='openpyxl')
                self.logger.info(f"마스터 파일 로드: {MASTER_FILE_PATH.name} (행: {len(df)})")
                return df
            except Exception as e:
                self.logger.error(f"마스터 파일 읽기 실패: {str(e)}")
                if not CONTINUE_ON_ERROR:
                    raise
        return None

    def merge_data(self, master_df, daily_df, stock_code_col, date_str):
        """마스터 파일과 일일 데이터 병합"""
        if daily_df is None or len(daily_df) == 0:
            return master_df

        # 종목코드 감지
        daily_stock_col = self.detect_stock_code_column(daily_df)

        # 종목코드를 인덱스로 설정
        daily_df_indexed = daily_df.set_index(daily_stock_col).copy()

        # 마스터 파일이 없으면 새로 생성
        if master_df is None:
            result_df = daily_df_indexed.copy()
            result_df.index.name = stock_code_col if stock_code_col else '종목코드'
            self.logger.info(f"새 마스터 파일 생성 (행: {len(result_df)})")
            return result_df

        master_df_indexed = master_df.set_index(stock_code_col)

        # 일일 데이터의 칼럼명 정규화 (날짜 추가)
        renamed_cols = {}
        for col in daily_df_indexed.columns:
            if col not in master_df_indexed.columns:
                # 새로운 데이터: 날짜 추가
                new_col = f"{col}_{date_str}"
                renamed_cols[col] = new_col

        daily_df_indexed.rename(columns=renamed_cols, inplace=True)

        # 마스터와 병합 (outer join으로 모든 종목 유지)
        result_df = master_df_indexed.copy()

        for idx in daily_df_indexed.index:
            for col in daily_df_indexed.columns:
                if idx not in result_df.index:
                    result_df.loc[idx] = None

                value = daily_df_indexed.loc[idx, col]
                if pd.notna(value):
                    result_df.loc[idx, col] = value

        # 미싱 칼럼 추가
        for col in daily_df_indexed.columns:
            if col not in result_df.columns:
                result_df[col] = None

        self.logger.info(f"데이터 병합 완료 (행: {len(result_df)}, 칼럼: {len(result_df.columns)})")
        return result_df

    def save_master_file(self, master_df):
        """마스터 파일 저장"""
        MASTER_DIR.mkdir(parents=True, exist_ok=True)

        try:
            # 기존 파일 백업
            if MASTER_FILE_PATH.exists():
                backup_path = MASTER_FILE_PATH.with_stem(
                    f"{MASTER_FILE_PATH.stem}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                )
                MASTER_FILE_PATH.rename(backup_path)
                self.logger.info(f"기존 파일 백업: {backup_path.name}")

            # 새 파일 저장
            with pd.ExcelWriter(MASTER_FILE_PATH, engine='openpyxl') as writer:
                master_df.to_excel(writer, sheet_name='종목별_데이터')

            self.logger.info(f"마스터 파일 저장: {MASTER_FILE_PATH.name}")
        except Exception as e:
            self.logger.error(f"마스터 파일 저장 실패: {str(e)}")
            if not CONTINUE_ON_ERROR:
                raise

    def move_to_processed(self, file_path):
        """처리된 파일을 processed 폴더로 이동"""
        try:
            processed_file = PROCESSED_DIR / f"{file_path.stem}{PROCESSED_FILE_MARKER}{file_path.suffix}"
            file_path.rename(processed_file)
            self.logger.info(f"처리 완료 파일 이동: {processed_file.name}")
        except Exception as e:
            self.logger.error(f"파일 이동 실패: {file_path.name} - {str(e)}")
            if not CONTINUE_ON_ERROR:
                raise

    def run(self):
        """메인 실행 함수"""
        self.logger.info("=" * 60)
        self.logger.info("주식 거래량 데이터 통합 시작")
        self.logger.info("=" * 60)

        try:
            # 처리할 파일 찾기
            excel_files = self.get_excel_files()

            if not excel_files:
                self.logger.info("처리할 파일 없음")
                return

            self.logger.info(f"처리할 파일: {len(excel_files)}개")

            # 마스터 파일 로드
            master_df = self.load_master_file()

            # 각 파일 처리
            for file_path in excel_files:
                self.logger.info(f"\n--- 파일 처리: {file_path.name} ---")

                # 일일 파일 읽기
                daily_df = self.read_daily_file(file_path)
                if daily_df is None:
                    continue

                # 날짜 추출 (파일명에서)
                date_str = file_path.stem

                # 마스터 칼럼명 감지
                stock_code_col = MANUAL_STOCK_CODE_COLUMN or self.detect_stock_code_column(
                    master_df if master_df is not None else daily_df
                )

                # 데이터 병합
                master_df = self.merge_data(master_df, daily_df, stock_code_col, date_str)

                # 처리된 파일 이동
                self.move_to_processed(file_path)

            # 마스터 파일 저장
            if master_df is not None and len(master_df) > 0:
                self.save_master_file(master_df)

            self.logger.info("=" * 60)
            self.logger.info("주식 거래량 데이터 통합 완료")
            self.logger.info("=" * 60)

        except Exception as e:
            self.logger.error(f"예상 외 오류 발생: {str(e)}", exc_info=True)
            if not CONTINUE_ON_ERROR:
                sys.exit(1)


def main():
    """진입점"""
    merger = StockDataMerger()
    merger.run()


if __name__ == "__main__":
    main()
