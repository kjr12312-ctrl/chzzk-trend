@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [%date% %time%] 치지직 수집기 실행 중... >> collector_schedule.log
python collector.py >> collector_schedule.log 2>&1
echo [%date% %time%] 수집 완료 >> collector_schedule.log
echo. >> collector_schedule.log
