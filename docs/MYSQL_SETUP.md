# MySQL setup (every laptop) - section for the README

1. Install MySQL 8 and start it. Then install the Python driver: `pip install mysqlclient`
   (on Windows, if it fails, install the wheel for your Python version; on Linux: `sudo apt install libmysqlclient-dev pkg-config`).
2. Open the MySQL shell as root: `mysql -u root -p`
3. Create the database and a user (utf8mb4 is needed for accents and emojis):

```sql
CREATE DATABASE ensiasd_connect CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'ensiasd'@'localhost' IDENTIFIED BY 'choose_a_password';
GRANT ALL PRIVILEGES ON ensiasd_connect.* TO 'ensiasd'@'localhost';
FLUSH PRIVILEGES;
```
   `python manage.py test` creates and deletes a `test_ensiasd_connect` database, so also run:
   `GRANT ALL PRIVILEGES ON test_ensiasd_connect.* TO 'ensiasd'@'localhost';`
4. Copy `.env.example` to `.env` and fill in (never commit `.env`):
   `DB_NAME=ensiasd_connect`, `DB_USER=ensiasd`, `DB_PASSWORD=choose_a_password`, `DB_HOST=127.0.0.1`, `DB_PORT=3306`
5. Create the tables and run the tests:

```
python manage.py migrate
python manage.py test
```
6. Demo data: the `seed` command is not merged yet. When it is, run `python manage.py seed`
   (add `--reset` to wipe old demo accounts first). Users log in with their **e-mail address**,
   not a username (`USERNAME_FIELD = "email"` in `accounts/models.py`).

Note: `AUTH_USER_MODEL = "accounts.User"` is already set in `config/settings.py`; it must stay set
before the first `migrate`. `MEDIA_ROOT` / `MEDIA_URL` are needed for image fields (Pillow is in requirements.txt).
