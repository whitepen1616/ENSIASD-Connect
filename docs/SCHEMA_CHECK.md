# Check that the migrated tables match the design

Run in the MySQL shell: `USE ensiasd_connect;` then `SHOW CREATE TABLE <table>\G` for each table below.

| Table | Must have |
|---|---|
| accounts_user | `role` column; `email` UNIQUE (it is the login field, there is no username) |
| accounts_student | `user_id` primary key + FK to accounts_user (ON DELETE handled by Django = cascade) |
| accounts_club | `user_id` primary key + FK; `name` |
| posts_post (once the Post model, K04, is merged) | FK `club_id` (cascade); `status` default 'pending'; FK `reviewed_by_id` nullable (SET NULL); index on (status, created_at) |
| posts_event (once K04 is merged) | `post_id` UNIQUE (one event per post) + FK; index on `event_date` |
| reclamations_reclamation | FK `student_id`, FK `club_id` (cascade); `is_read` default 0; index on (club_id, is_read) |

Note: Django applies the cascade rules itself (not as ON DELETE in MySQL), so test them with
`python manage.py test reclamations.tests.ReclamationStorageTests` (covers the reclamation cascades; the
post/event cascade tests go in `posts/tests.py` once the Post and Event models exist).

Quick checks: `SHOW INDEX FROM posts_post;` and `SELECT COUNT(*) FROM posts_post GROUP BY status;` after seeding
(should show pending, approved and declined rows).
