# Deploy on PythonAnywhere

The app runs on PythonAnywhere with its MySQL database. Replace `USERNAME` with the PythonAnywhere account name.
The site will be at `https://USERNAME.pythonanywhere.com`.

## 1. Create the database
1. **Databases** tab: set a MySQL password, then create a database named `ensiasd_connect`.
   PythonAnywhere names it `USERNAME$ensiasd_connect`.
2. Note the host shown on that page: `USERNAME.mysql.pythonanywhere-services.com`.

## 2. Get the code
Open a **Bash console**:
```bash
git clone https://github.com/whitepen1616/ensiasd-connect.git
cd ensiasd-connect
python3.12 -m venv ~/.venvs/ensiasd
source ~/.venvs/ensiasd/bin/activate
pip install -r requirements.txt
```
(The repository is private: use a GitHub personal access token as the password when `git clone` asks.)

## 3. Create `.env`
```bash
cp .env.example .env
nano .env
```
```
DEBUG=False
SECRET_KEY=<a long random string, e.g. from: python -c "import secrets; print(secrets.token_urlsafe(50))">
ALLOWED_HOSTS=USERNAME.pythonanywhere.com
CSRF_TRUSTED_ORIGINS=https://USERNAME.pythonanywhere.com
DB_NAME=USERNAME$ensiasd_connect
DB_USER=USERNAME
DB_PASSWORD=<the MySQL password from step 1>
DB_HOST=USERNAME.mysql.pythonanywhere-services.com
DB_PORT=3306
```

## 4. Tables, static files, demo data
```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py seed
```

## 5. Web app
1. **Web** tab: *Add a new web app* -> *Manual configuration* -> Python 3.12.
2. **Virtualenv**: `/home/USERNAME/.venvs/ensiasd`
3. **Source code** and **Working directory**: `/home/USERNAME/ensiasd-connect`
4. Click the **WSGI configuration file** link and replace its content with:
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
   (`config/settings.py` reads `.env` itself, so no other variable is needed here.)
5. **Static files** section, add two mappings:

   | URL | Directory |
   |---|---|
   | `/static/` | `/home/USERNAME/ensiasd-connect/staticfiles` |
   | `/media/` | `/home/USERNAME/ensiasd-connect/media` |

6. Turn **Force HTTPS** on, then click **Reload**.

## 6. Check
Open `https://USERNAME.pythonanywhere.com`, log in as `etudiant@ensiasd.ma`, `club.info@ensiasd.ma` and `bde@ensiasd.ma`
(password `Demo12345!`), and walk through feed, create post, review queue, calendar and reclamations.
If a page shows "Server Error (500)", read the **error log** linked on the Web tab.

## Update after new commits
```bash
cd ~/ensiasd-connect && git pull
source ~/.venvs/ensiasd/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
```
Then click **Reload** on the Web tab.

Note: tests are run locally (see the README); a free PythonAnywhere account cannot create the separate test database.
