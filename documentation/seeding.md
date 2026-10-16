# Current demonstration data

The `seed` command lives in `infrastructure/management/commands/seed.py`. 

## Seed Records
To prevent re-generation of users that have already been created from seeding, we maintain keys and records mapping users to seeding.

A key: `demo/student/pre-algebra-101`

Mapped to user: `Jane Doe` w/ email ``

### Emails
Emails are generated in the form of `first.last#@example.com`

### Teachers:
- `"demo/teacher/1"` 
- `"demo/teacher/2"`


### Courses:
| Course Name | Course Code | Section | Teacher
|-----|-----|-----|----|
Pre-Algebra  | ALG 100 | 101 | `"demo/teacher/1"`
Pre-Algebra | ALG 100 | 102 | `"demo/teacher/1"`
Algebra I | ALG 150 | 101 | `"demo/teacher/2"`
Algebra II | ALG 200 | 101 | `"demo/teacher/2"`

### Students: 
