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
python manage.py seed_demo || goto fail
echo Open http://127.0.0.1:8000/
echo Demo accounts: organizer or student   Password: Gather!Demo27
start "" http://127.0.0.1:8000/
python manage.py runserver 127.0.0.1:8000 --noreload
:fail
pause
