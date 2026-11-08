# Current demonstration data
The `PASSWORD` for the seeded users is the same. It is `Demoing1` 

The `seed` command lives in `infrastructure/management/commands/seed.py`. 

Use the `administration` page to view all the seeded users, courses, and enrollments.

## Seed Data
Use this command to run seeding.
```powershell
docker compose exec -T web python manage.py seed 
```

### Admin Superuser
An admin superuser is created when seeding. The credentials are below.

Email: `admin@example.com`

Password: `Demoing1`

## Seed Records
To prevent re-generation of users that have already been created from seeding, we maintain keys and records mapping users to seeding.

A key: `demo/student/pre-algebra-101`

Mapped to user: `Jane Doe` w/ email `Jane.Doe@example.com`

Seeding is based on a `SEED_KEY`, which allows us all to have the same mock data.

### Emails and Users
`Faker` generates fake names for users.

Emails are generated in the form of `first.last#@example.com`

### Teachers:
Key | Name | Email | Password
|---|---|---|---|
`"demo/teacher/1"`| Kelly Obrien | kelly.obrien@example.com | `Demoing1`
`"demo/teacher/2"` | Mark Bailey | mark.bailey@example.com | `Demoing1`



Find the teachers in the administration portal. You can sign into their accounts with the shared `PASSWORD` 
### Courses:
| Course Name | Course Code | Section | Teacher
|-----|-----|-----|----|
Pre-Algebra  | ALG 100 | 101 | `"demo/teacher/1"`
Pre-Algebra | ALG 100 | 102 | `"demo/teacher/1"`
Algebra I | ALG 150 | 101 | `"demo/teacher/2"`
Algebra II | ALG 200 | 101 | `"demo/teacher/2"`

### Students: 
Seeding specifies that a range of 10-30 students are assigned to a class roster. Exclusive enrollment for now. 

You can view them in the administration portal. Sign into them with the shared `PASSWORD`

### Statistics demo

Run `docker compose exec -T web python manage.py seed` after updating the application.
Sign in as `kelly.obrien@example.com` and open Pre-Algebra section 101.
The statistics seeder creates one assignment with graded, ungraded, and missing
submissions, plus one quiz with submissions from half the roster. The dashboard
and Statistics page display this data. Rerunning seeding preserves existing scores
and student activity.
