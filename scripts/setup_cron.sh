#!/bin/bash
# 주식 거래량 데이터 자동 통합 솔루션 - Cron 설정 스크립트

# 현재 스크립트 경로
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_PATH=$(which python3)

echo "=================================================="
echo "주식 거래량 데이터 자동 통합 - Cron 설정"
echo "=================================================="
echo ""

if [ -z "$PYTHON_PATH" ]; then
    echo "❌ Python3를 찾을 수 없습니다."
    echo "먼저 Python3를 설치해주세요."
    exit 1
fi

echo "✅ Python3 경로: $PYTHON_PATH"
echo "✅ 스크립트 경로: $SCRIPT_DIR/merge_daily_data.py"
echo ""

# 실행 권한 추가
chmod +x "$SCRIPT_DIR/merge_daily_data.py"
echo "✅ 스크립트 실행 권한 추가"
echo ""

# Cron 작업 등록
CRON_COMMAND="0 9 * * * $PYTHON_PATH $SCRIPT_DIR/merge_daily_data.py"

echo "설정할 Cron 작업:"
echo "$CRON_COMMAND"
echo ""

# 기존 Cron 확인
if crontab -l 2>/dev/null | grep -q "merge_daily_data.py"; then
    echo "⚠️  이미 등록된 Cron 작업이 있습니다."
    echo ""
    echo "기존 Cron 작업:"
    crontab -l | grep "merge_daily_data.py"
    echo ""
    read -p "기존 작업을 제거하고 새로 등록하시겠습니까? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        (crontab -l | grep -v "merge_daily_data.py" ; echo "$CRON_COMMAND") | crontab -
        echo "✅ Cron 작업이 업데이트되었습니다."
    else
        echo "작업을 취소했습니다."
        exit 0
    fi
else
    (crontab -l 2>/dev/null; echo "$CRON_COMMAND") | crontab -
    echo "✅ Cron 작업이 등록되었습니다."
fi

echo ""
echo "=================================================="
echo "설정 완료!"
echo "=================================================="
echo ""
echo "📌 설정 정보:"
echo "- 실행 시간: 매일 09:00"
echo "- 실행 스크립트: $SCRIPT_DIR/merge_daily_data.py"
echo "- 입력 폴더: $(dirname "$SCRIPT_DIR")/inbox"
echo "- 출력 파일: $(dirname "$SCRIPT_DIR")/master/stock_master.xlsx"
echo "- 로그 폴더: $(dirname "$SCRIPT_DIR")/logs"
echo ""
echo "이제 inbox 폴더에 파일만 저장하면 자동으로 처리됩니다."
echo ""
echo "Cron 작업 확인:"
echo "crontab -l"
echo ""
echo "Cron 편집:"
echo "crontab -e"
echo ""
echo "로그 확인:"
echo "tail -f $(dirname "$SCRIPT_DIR")/logs/merge_*.log"
