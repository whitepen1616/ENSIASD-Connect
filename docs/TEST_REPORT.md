# Test report - Ensiasd Connect

Run on 13/12/2026 with `python manage.py test` on MySQL 8.0 (Django 5.2, Python 3.13).
Result: **68 tests, 68 passed, 0 failed** (accounts 36, posts 21, reclamations 11).
The same suite also passes on SQLite (`DB_ENGINE=django.db.backends.sqlite3`).

| ID | Area | What is tested | Owner | Test | Result |
|---|---|---|---|---|---|
| T01 | Accounts | Login with valid credentials | Aymane | LoginTests.test_valid_login_redirects_to_feed, test_next_parameter_is_followed | PASS (13/12/2026) |
| T02 | Accounts | Login with invalid credentials refused | Aymane | LoginTests.test_wrong_password_shows_error, test_unknown_email_refused, test_empty_fields_refused, test_inactive_account_refused | PASS (13/12/2026) |
| T03 | Accounts | Role access refused (student on club page, etc.) | Aymane | RoleDecoratorTests (3 tests), AccessControlTests (2 tests) | PASS (13/12/2026) |
| T04 | Posts | A new post stays pending | Ismail | PostViewTests.test_club_creates_post_and_it_stays_pending | PASS (13/12/2026) |
| T05 | Posts | Only approved posts appear in the feed | Ismail | PostViewTests.test_only_approved_posts_appear_in_feed | PASS (13/12/2026) |
| T06 | Posts | Only admin can approve | Ismail | PostViewTests.test_only_admin_can_access_review_queue_and_approve_or_decline, test_admin_can_approve_pending_post | PASS (13/12/2026) |
| T07 | Posts | Event shows on calendar only if approved | Ismail | PostViewTests.test_event_appears_on_calendar_only_when_post_is_approved | PASS (13/12/2026) |
| T08 | Database | Reclamation stored with defaults (is_read false, created_at set) | Ghofrane | ReclamationStorageTests.test_reclamation_is_stored_with_defaults | PASS (13/12/2026) |
| T09 | Database | Deleting a club deletes its reclamations | Ghofrane | ReclamationStorageTests.test_deleting_a_club_deletes_its_reclamations | PASS (13/12/2026) |
| T10 | Database | Deleting a student deletes their reclamations | Ghofrane | ReclamationStorageTests.test_deleting_a_student_deletes_their_reclamations | PASS (13/12/2026) |
| T11 | Database | Post pending by default, event linked, cascades, reviewer SET NULL | Ghofrane / Ismail | PostStorageTests (all 5 tests) | PASS (13/12/2026) |
| T12 | Reclamations | Student sends a reclamation to the BDE | Ghofrane | ReclamationViewTests.test_student_can_send_a_reclamation_to_the_bde | PASS (13/12/2026) |
| T13 | Reclamations | Too short subject/message refused | Ghofrane | ReclamationViewTests.test_short_subject_or_message_is_refused | PASS (13/12/2026) |
| T14 | Reclamations | Club sees only its own reclamations | Ghofrane | ReclamationViewTests.test_club_sees_only_its_own_reclamations | PASS (13/12/2026) |
| T15 | Reclamations | Club marks a reclamation as read | Ghofrane | ReclamationViewTests.test_club_can_mark_its_reclamation_as_read | PASS (13/12/2026) |
| T16 | Reclamations | Club cannot mark another club's reclamation (404) | Ghofrane | ReclamationViewTests.test_club_cannot_mark_another_clubs_reclamation | PASS (13/12/2026) |
| T17 | Reclamations | Wrong role / anonymous / admin without club refused | Ghofrane | ReclamationViewTests.test_wrong_role_and_anonymous_are_refused, test_admin_without_club_gets_403_not_a_crash | PASS (13/12/2026) |
| T17b | Reclamations | "Send a reclamation" from a club profile preselects the club | Ghofrane | ReclamationViewTests.test_form_page_opens_and_preselects_club_from_profile_link | PASS (13/12/2026) |
| T18 | Seed | `seed` creates demo data, runs twice without duplicates, `seed --reset` recreates it | Ghofrane | SeedCommandTests (3 tests) + manual run on MySQL | PASS (13/12/2026) |
| T19 | Manual | Each demo account (student, club, admin) opens its main pages without error | Team | manual check after `seed` | PASS (13/12/2026) |

Other automated tests in the suite (all PASS): club profile and logo upload, personal profile and password change,
admin site user creation, error pages 404/500, feed pagination, post with event, partial event refused,
status cannot be forced on creation, logout requires POST, external `next` ignored.

## Test plan (rules)
1. Everyone runs `python manage.py test` before opening a PR.
2. Before the demo, run the full suite on MySQL and fill the Result column.
3. Manual check: run `python manage.py seed`, log in with each demo account and walk through the main screens.
