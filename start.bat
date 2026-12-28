@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3 -m venv .venv || python -m venv .venv || goto fail
)
call .venv\Scripts\activate.bat || goto fail
python -m pip install -r requirements.txt || goto fail
if not exist .localkey python -c "import secrets; open('.localkey','w').write(secrets.token_hex(48))"
set /p DJANGO_SECRET_KEY=<.localkey
python manage.py migrate || goto fail
python manage.py shell -c "from django.contrib.auth.models import User; import sys; sys.exit(0 if User.objects.filter(is_staff=True).exists() else 1)"
if errorlevel 1 python manage.py createsuperuser || goto fail
set "demo="
set /p "demo=Load example events? [Y/n] "
if /i not "%demo%"=="n" python manage.py seed_demo || goto fail
echo Open http://127.0.0.1:8000/
python manage.py runserver 127.0.0.1:8000 --noreload
:fail
pause
