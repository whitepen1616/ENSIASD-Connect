# Test report - Ensiasd Connect

Fill the "Result" column after running `python manage.py test` on MySQL (PASS / FAIL + date).
Rows T01-T12 are from the other members: copy the real test names from their PRs.

| ID | Area | What is tested | Owner | Test | Result |
|---|---|---|---|---|---|
| T01 | Accounts | Login with valid credentials | Aymane | accounts.tests | |
| T02 | Accounts | Login with invalid credentials refused | Aymane | accounts.tests | |
| T03 | Accounts | Role access refused (student on club page, etc.) | Aymane | accounts.tests | |
| T04 | Posts | A new post stays pending | Ismail | PostViewTests.test_club_creates_post_and_it_stays_pending | PASS (13/12/2026) |
| T05 | Posts | Only approved posts appear in the feed | Ismail | PostViewTests.test_only_approved_posts_appear_in_feed | PASS (13/12/2026) |
| T06 | Posts | Only admin can approve | Ismail | PostViewTests.test_only_admin_can_access_review_queue_and_approve_or_decline, test_admin_can_approve_pending_post | PASS (13/12/2026) |
| T07 | Posts | Event shows on calendar only if approved | Ismail | PostViewTests.test_event_appears_on_calendar_only_when_post_is_approved | PASS (13/12/2026) |
| T08 | Database | Reclamation stored with defaults (is_read false, created_at set) | Ghofrane | ReclamationStorageTests.test_reclamation_is_stored_with_defaults | |
| T09 | Database | Deleting a club deletes its reclamations | Ghofrane | ReclamationStorageTests.test_deleting_a_club_deletes_its_reclamations | |
| T10 | Database | Deleting a student deletes their reclamations | Ghofrane | ReclamationStorageTests.test_deleting_a_student_deletes_their_reclamations | |
| T11 | Database | Post pending by default, event linked, cascades, reviewer SET NULL | Ghofrane / Ismail | PostStorageTests (all 5 tests) | PASS (13/12/2026) |
| T12 | Reclamations | Student sends a reclamation to the BDE | Ghofrane | ReclamationViewTests.test_student_can_send_a_reclamation_to_the_bde | |
| T13 | Reclamations | Too short subject/message refused | Ghofrane | ReclamationViewTests.test_short_subject_or_message_is_refused | |
| T14 | Reclamations | Club sees only its own reclamations | Ghofrane | ReclamationViewTests.test_club_sees_only_its_own_reclamations | |
| T15 | Reclamations | Club marks a reclamation as read | Ghofrane | ReclamationViewTests.test_club_can_mark_its_reclamation_as_read | |
| T16 | Reclamations | Club cannot mark another club's reclamation (404) | Ghofrane | ReclamationViewTests.test_club_cannot_mark_another_clubs_reclamation | |
| T17 | Reclamations | Wrong role / anonymous / admin without club refused | Ghofrane | ReclamationViewTests.test_wrong_role_and_anonymous_are_refused, test_admin_without_club_gets_403_not_a_crash | |
| T17b | Reclamations | "Send a reclamation" from a club profile preselects the club | Ghofrane | ReclamationViewTests.test_form_page_opens_and_preselects_club_from_profile_link | |
| T18 | Seed | `seed` runs twice without error, `seed --reset` works (once the command is merged) | Ghofrane | manual | |

## Test plan (rules)
1. Everyone runs `python manage.py test` before opening a PR.
2. Before the demo (Thu 10 Dec), run the full suite on MySQL and on the PythonAnywhere deployment, fill the Result column.
3. Manual check: log in with each demo account and walk through the main screens.
