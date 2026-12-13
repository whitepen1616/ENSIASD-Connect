# Deploy on PythonAnywhere (free Beginner plan)

The free Beginner plan has no MySQL, so the deployed site uses **SQLite** (one file, `db.sqlite3`, next to `manage.py`).
Development and tests still run on MySQL 8 (see the README). Replace `USERNAME` with the PythonAnywhere account name;
the site will be at `https://USERNAME.pythonanywhere.com`.

## 1. Get a GitHub token (the repository is private)
On GitHub: **Settings -> Developer settings -> Personal access tokens -> Fine-grained tokens -> Generate new token**.
Repository access: *Only select repositories* -> `ensiasd-connect`. Permissions: *Contents: Read-only*. Copy the token.
(Free PythonAnywhere accounts can only reach whitelisted sites; github.com is on the list.)

## 2. Get the code
PythonAnywhere **Consoles** tab -> **Bash**:
```bash
git clone https://github.com/whitepen1616/ensiasd-connect.git
```
Username: your GitHub login. Password: paste the token (nothing is shown while you paste, press Enter).
```bash
cd ensiasd-connect
python3.12 -m venv ~/.venvs/ensiasd
source ~/.venvs/ensiasd/bin/activate
pip install "Django>=5.0,<5.3" "Pillow>=10.0" "python-dotenv>=1.0"
```
(`mysqlclient` from requirements.txt is not needed with SQLite.)

## 3. Create `.env`
```bash
cat > .env <<EOT
DEBUG=False
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(50))")
ALLOWED_HOSTS=USERNAME.pythonanywhere.com
CSRF_TRUSTED_ORIGINS=https://USERNAME.pythonanywhere.com
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3
EOT
```

## 4. Tables, static files, demo data
```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py seed
```

## 5. Web app
1. **Web** tab: *Add a new web app* -> Next -> *Manual configuration* -> *Python 3.12* -> Next.
2. **Virtualenv** section: `/home/USERNAME/.venvs/ensiasd`
3. **Code** section: Source code and Working directory: `/home/USERNAME/ensiasd-connect`
4. Click the **WSGI configuration file** link, delete everything in it and paste:
   ```python
   import os
   import sys

   path = "/home/USERNAME/ensiasd-connect"
   if path not in sys.path:
       sys.path.insert(0, path)
   os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```
   Click **Save**. (`config/settings.py` reads `.env` itself.)
5. **Static files** section, add two rows:

   | URL | Directory |
   |---|---|
   | `/static/` | `/home/USERNAME/ensiasd-connect/staticfiles` |
   | `/media/` | `/home/USERNAME/ensiasd-connect/media` |

6. **Security** section: turn **Force HTTPS** on. Then click the green **Reload** button at the top.

## 6. Check
Open `https://USERNAME.pythonanywhere.com`, log in as `etudiant@ensiasd.ma`, `club.info@ensiasd.ma` and `bde@ensiasd.ma`
(password `Demo12345!`), and walk through feed, create post, review queue, calendar and reclamations.
If a page shows "Server Error (500)" or "Something went wrong", open the **error log** linked on the Web tab.

## Update after new commits
```bash
cd ~/ensiasd-connect && git pull
source ~/.venvs/ensiasd/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
```
Then click **Reload** on the Web tab.

Notes: the free plan must be renewed by clicking "Run until 3 months from today" on the Web tab before it expires.
Tests are run locally on MySQL (see the README), not on PythonAnywhere.
