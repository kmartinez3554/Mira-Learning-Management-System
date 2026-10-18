# Current demonstration data

The `seed` command lives in `infrastructure/management/commands/seed.py`. Django discovers it through the installed infrastructure app; the command name and startup behavior are unchanged.

Each container start creates missing sample records without resetting existing passwords, names, or assignments:

- Teachers: `teacher1@example.com` through `teacher3@example.com`.
- Students: `student1@example.com` through `student8@example.com`.
- First name: `Teacher` or `Student`; last name: the account number.
- Password: the capitalized role followed by the account number, such as `Teacher1` or `Student1`.
- Four Algebra I sections, ten enrollments, and six assignments.

Teacher 1 owns sections A/B; Teacher 2 owns C/Archived (inactive). Students 1–7 alternate between A/B, and students 1–3 also enroll in C. Teacher 3 and Student 8 have no courses.

| Section | Assignment | Status | Due relative to first seeding |
|---|---|---|---|
| A | Variables and Expressions | Draft | None |
| B | One-Step Equations | Published | +7 days |
| A | Two-Step Equations | Published | -2 days |
| B | Linear Equations Review | Closed | -7 days |
| A | Inequalities Practice | Published | None |
| B | Graphing Linear Functions | Draft | +14 days |

Sections C/Archived have no assignments.

To seed manually, run `docker compose exec web python manage.py seed`.

The passwords for the accounts are set in the form of the email's prefix, with the first letter capitalized.
I.e. `student1@example.com` password is `Student1`

