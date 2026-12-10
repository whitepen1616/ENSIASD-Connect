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
   `ALL PRIVILEGES` on this database is needed because `python manage.py test` creates and deletes a
   `test_ensiasd_connect` database; the line above covers it only if you also run:
   `GRANT ALL PRIVILEGES ON test_ensiasd_connect.* TO 'ensiasd'@'localhost';`
4. Copy `.env.example` to `.env` and fill in (never commit `.env`):
   `DB_NAME=ensiasd_connect`, `DB_USER=ensiasd`, `DB_PASSWORD=choose_a_password`, `DB_HOST=127.0.0.1`, `DB_PORT=3306`
5. Create the tables and demo data:

```
python manage.py migrate
python manage.py seed            # add --reset to wipe old demo accounts first
python manage.py test
```
6. Demo logins after seeding: `admin/admin1234`, `student1`..`student3` / `demo1234`, clubs `bde`, `robotics`, `music` / `demo1234`.

Important for Aymane (settings.py): `AUTH_USER_MODEL = "accounts.User"` must be set BEFORE the first `migrate`,
and `MEDIA_ROOT` / `MEDIA_URL` are needed for image fields (Pillow in requirements.txt).
