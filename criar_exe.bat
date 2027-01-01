@echo off
cd /d "%~dp0"
python -m pip install rawpy pillow pyinstaller || goto erro
python -m PyInstaller --noconfirm --onefile --windowed --name "CR3 para JPG" --icon cr3_para_jpg.ico --collect-all rawpy cr3_para_jpg.py || goto erro
echo.
echo Pronto! O programa esta na pasta "dist".
pause
exit /b
:erro
echo.
echo Algo deu errado. Copie a mensagem acima.
pause
