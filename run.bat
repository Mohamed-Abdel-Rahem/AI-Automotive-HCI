@echo off

SET PYTHON311=C:\Users\eng ahmed\AppData\Local\Programs\Python\Python311\python.exe
SET PYTHON310=C:\Users\eng ahmed\AppData\Local\Programs\Python\Python310\python.exe

IF EXIST "%PYTHON311%" (
    echo Using Python 3.11
    "%PYTHON311%" main_launcher.py
    GOTO END
)

IF EXIST "%PYTHON310%" (
    echo Using Python 3.10
    "%PYTHON310%" main_launcher.py
    GOTO END
)

echo Using default python
python main_launcher.py

:END
pause
