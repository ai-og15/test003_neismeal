@echo off
REM 학교 급식 조회 프로그램 빌드 스크립트

echo ========================================
echo 학교 급식 조회 프로그램 빌드 시작
echo ========================================

REM Python 경로 설정
set PYTHON_PATH=C:/vscodeProject/test003_neismeal/.venv/Scripts/python.exe

REM PyInstaller 실행
echo.
echo PyInstaller를 이용하여 EXE 파일을 생성중입니다...
echo.

%PYTHON_PATH% -m PyInstaller --onefile --windowed --icon=app.ico --name "급식조회" neismeal.py

if errorlevel 1 (
    echo.
    echo 빌드 실패!
    pause
    exit /b 1
)

echo.
echo ========================================
echo 빌드 완료!
echo EXE 파일: dist/급식조회.exe
echo ========================================
echo.
pause
