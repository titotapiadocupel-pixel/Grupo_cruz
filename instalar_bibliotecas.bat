@echo off
echo ==============================================
echo Instalando bibliotecas principales de ChronoCarbon
echo ==============================================
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py -m pip install -r requirements_extra.txt
echo.
echo Instalacion finalizada.
pause
