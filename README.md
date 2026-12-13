# ENSIASD Connect

Web app where ENSIASD clubs and the BDE share announcements, activities and events in one place.
Clubs publish posts, the BDE admin approves or declines them, and students see one feed of approved posts,
a calendar of upcoming events, club profiles, and can send a reclamation to a club or to the BDE.

Stack: Python 3.12+, Django 5.2, MySQL 8, Django templates + CSS (light and dark theme).

![Feed](docs/screenshots/02-feed-student-desktop.png)

## Live demo

**https://nrd.pythonanywhere.com**

Log in with one of these accounts (password for all: `Demo12345!`):

| Role | E-mail | What to try |
|---|---|---|
| Student | etudiant@ensiasd.ma | Feed, calendar, club profiles, send a reclamation |
| Club | club.info@ensiasd.ma | Create a post (with an image or an event), "Mes publications", read reclamations |
| Admin (BDE) | bde@ensiasd.ma | Review queue: approve or decline pending posts |

A new post from a club only appears in the feed after the admin approves it.


## Features by role

| Role | Can do |
|---|---|
| Student | Read the feed and the calendar, browse club profiles, send a reclamation, edit their profile picture and password |
| Club | Everything a student sees, plus create posts (text, image, optional event), see its own posts with their status, read and mark its reclamations, edit its club profile |
| Admin (BDE) | Review queue: approve or decline pending posts; publishes as the BDE club; Django admin at `/admin/` |

## Project structure

```
config/        settings, root urls, wsgi
accounts/      User (login by e-mail, role), Student, Club, login/logout, role decorators, profiles, seed command
posts/         Post and Event, feed, create post, my posts, review queue, calendar
reclamations/  Reclamation form and club inbox
templates/     all HTML templates (base.html, error pages 403/404/500/csrf)
static/        CSS, JS (theme toggle), fonts, logo
docs/          MySQL setup, test report, deployment guide, screenshots
```

## Install

1. Clone and create a virtual environment:
   ```bash
   git clone https://github.com/whitepen1616/ensiasd-connect.git
   cd ensiasd-connect
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
   On Linux, `mysqlclient` needs `sudo apt install libmysqlclient-dev pkg-config` first.
2. Create the MySQL database and user (full steps in [docs/MYSQL_SETUP.md](docs/MYSQL_SETUP.md)):
   ```sql
   CREATE DATABASE ensiasd_connect CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'ensiasd'@'localhost' IDENTIFIED BY 'choose_a_password';
   GRANT ALL PRIVILEGES ON ensiasd_connect.* TO 'ensiasd'@'localhost';
   GRANT ALL PRIVILEGES ON test_ensiasd_connect.* TO 'ensiasd'@'localhost';
   ```
3. Copy `.env.example` to `.env` and fill in `SECRET_KEY`, `DB_USER`, `DB_PASSWORD` (never commit `.env`).

## Run

```bash
python manage.py migrate
python manage.py seed          # demo accounts and posts
python manage.py runserver
```

Open http://127.0.0.1:8000 and log in with an **e-mail address**.

## Demo accounts (created by `seed`)

All accounts use the password `Demo12345!`.

| Role | E-mail |
|---|---|
| Admin (BDE) | bde@ensiasd.ma |
| Club | club.info@ensiasd.ma, club.robotique@ensiasd.ma, club.sport@ensiasd.ma, club.culture@ensiasd.ma, club.enactus@ensiasd.ma |
| Student | etudiant@ensiasd.ma, salma@ensiasd.ma |

`python manage.py seed` can be run again safely (it does nothing if the demo data exists).
`python manage.py seed --reset` deletes the demo accounts and everything linked to them, then recreates them.
To create your own admin: `python manage.py createsuperuser`.

## Test

```bash
python manage.py test
```

68 tests (accounts, posts, reclamations, seed), all passing on MySQL 8. Results per feature are in
[docs/TEST_REPORT.md](docs/TEST_REPORT.md). For a quick run without MySQL:
`DB_ENGINE=django.db.backends.sqlite3 DB_NAME=test.sqlite3 python manage.py test`.

## Deploy

Step by step guide for PythonAnywhere (free plan, SQLite): [docs/DEPLOY.md](docs/DEPLOY.md).

## Team

| Member | Part |
|---|---|
| Nourddine | Frontend: templates, CSS, design, screenshots |
| Aymane | Backend accounts: Django setup, login and roles, club profile, error pages, deployment |
| Ismail | Backend posts: create post, feed, review queue, calendar, post tests |
| Ghofrane | Database: models and migrations, reclamations, seed, test report |

Workflow: one branch per feature (`feature/<name>`), pull request reviewed by another member, merged into `main`.
Tasks K01-K30 are tracked on the GitHub Projects board.
