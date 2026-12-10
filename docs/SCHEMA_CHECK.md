# Check that the migrated tables match the design

Run in the MySQL shell: `USE ensiasd_connect;` then `SHOW CREATE TABLE <table>\G` for each table below.

| Table | Must have |
|---|---|
| accounts_user | `role` column + index on role; `username` UNIQUE |
| accounts_student | `user_id` UNIQUE + FK to accounts_user (ON DELETE handled by Django = cascade); `student_number` UNIQUE |
| accounts_club | `user_id` UNIQUE + FK; `name` UNIQUE; `is_bde` |
| posts_post | FK `club_id` (cascade); `status` default 'pending'; FK `reviewed_by_id` nullable (SET NULL); index on (status, created_at) |
| posts_event | `post_id` UNIQUE (one event per post) + FK; index on `event_date` |
| reclamations_reclamation | FK `student_id`, FK `club_id` (cascade); `is_read` default 0; index on (club_id, is_read) |

Note: Django applies the cascade rules itself (not as ON DELETE in MySQL), so test them with
`python manage.py test reclamations.tests.ReclamationStorageTests` (already covered: T10, T11).

Quick checks: `SHOW INDEX FROM posts_post;` and `SELECT COUNT(*) FROM posts_post GROUP BY status;` after seeding
(should show pending, approved and declined rows).
