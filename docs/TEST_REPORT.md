# Test report - Ensiasd Connect

Fill the "Result" column after running `python manage.py test` on MySQL (PASS / FAIL + date).
Rows T01-T12 are from the other members: copy the real test names from their PRs.

| ID | Area | What is tested | Owner | Test | Result |
|---|---|---|---|---|---|
| T01 | Accounts | Login with valid credentials | Aymane | accounts.tests | |
| T02 | Accounts | Login with invalid credentials refused | Aymane | accounts.tests | |
| T03 | Accounts | Role access refused (student on club page, etc.) | Aymane | accounts.tests | |
| T04 | Posts | A new post stays pending | Ismail | posts.tests | |
| T05 | Posts | Only approved posts appear in the feed | Ismail | posts.tests | |
| T06 | Posts | Only admin can approve | Ismail | posts.tests | |
| T07 | Posts | Event shows on calendar only if approved | Ismail | posts.tests | |
| T08 | Database | Reclamation stored with defaults (is_read false, created_at set) | Ghofrane | ReclamationStorageTests.test_reclamation_is_stored_with_defaults | |
| T09 | Database | Post pending by default, event stored and linked | Ghofrane | ReclamationStorageTests.test_post_is_pending_by_default_and_event_is_stored | |
| T10 | Database | Deleting a club cascades to posts, events, reclamations | Ghofrane | ReclamationStorageTests.test_deleting_a_club_deletes_its_posts_events_and_reclamations | |
| T11 | Database | Deleting the reviewer keeps the post (SET NULL) | Ghofrane | ReclamationStorageTests.test_deleting_the_reviewer_keeps_the_post | |
| T12 | Reclamations | Student sends a reclamation to the BDE | Ghofrane | ReclamationViewTests.test_student_can_send_a_reclamation_to_the_bde | |
| T13 | Reclamations | Too short subject/message refused | Ghofrane | ReclamationViewTests.test_short_subject_or_message_is_refused | |
| T14 | Reclamations | Club sees only its own reclamations | Ghofrane | ReclamationViewTests.test_club_sees_only_its_own_reclamations | |
| T15 | Reclamations | Club marks a reclamation as read | Ghofrane | ReclamationViewTests.test_club_can_mark_its_reclamation_as_read | |
| T16 | Reclamations | Club cannot mark another club's reclamation (404) | Ghofrane | ReclamationViewTests.test_club_cannot_mark_another_clubs_reclamation | |
| T17 | Reclamations | Wrong role / anonymous refused | Ghofrane | ReclamationViewTests.test_wrong_role_and_anonymous_are_refused | |
| T18 | Seed | `seed` runs twice without error, `seed --reset` works | Ghofrane | manual | |

## Test plan (rules)
1. Everyone runs `python manage.py test` before opening a PR.
2. Before the demo (Thu 10 Dec), run the full suite on MySQL and on the PythonAnywhere deployment, fill the Result column.
3. Manual check: log in with each demo account and walk through the main screens.
