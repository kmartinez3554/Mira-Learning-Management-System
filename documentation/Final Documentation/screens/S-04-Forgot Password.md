## Purpose

The Forgot Password page lets a teacher or grader who can't remember their password request a secure reset link by email. Students are told to contact their school administrator instead, because student passwords are managed by the school.

## Route and Access

Route: http://localhost:8000/forgot-password

Access: Anyone who is not logged in can open this page. Users who are already logged in are redirected to the course list.

Only active teacher and grader accounts are emailed a reset link. Student accounts are shown a message to contact their school administrator.

## Screenshots

### Forgot Password Page
![Forgot Password Page](S-04-Forgot-Password.png)

### Phone View (375px)
![Phone View](S-04-Forgot-Password-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Account Email Field | Allows the user to enter the email for their account. | Required. Must be a valid email address of 254 characters or fewer. |
| Send Reset Link Button | Sends a one-time password reset link to the email entered. | Valid email required. Student accounts are not sent a link. |
| Link Sent Message | Confirms that a reset link was sent if an account exists for that email. | Shown after a valid request. |
| Student Message | Tells students they can't reset their own password and should contact their school administrator. | Shown when the email belongs to an active student account. |
| Back to Login Link / Button | Returns the user to the login page. | None |
| Mira Logo | Returns the user to the landing page. | None |
| Landing Link | Returns the user to the landing page. | None |
| Administration Link | Takes the user to the administration page. | Administrator authentication required. |
| Mailpit Link | Opens Mailpit in a new tab so the reset email can be viewed. | None |

## Data

Tables: Reads `accounts_user`. Writes nothing. See [schema.md](../schema.md).

The page reads the users table to check whether the email belongs to an active student account. It does not create or change any database records.

For teacher and grader accounts, Mira builds a one-time reset link using Django's built-in password reset token and sends it by email through Mailpit with the subject "Reset your Mira password." The same "link sent" message is shown whether or not an account exists, so the page does not reveal which emails are registered.

## Navigation

Users arrive at the Forgot Password page from the "Reset it" link on the login page.

From the Forgot Password page, users can navigate to:

- S-02-Login
- S-06-Mailpit
- S-01-Landing
- Administration page

After the email is sent, the link inside it takes the user to:

- S-05-Reset Password

## Changes since the proposal

The proposal described resetting a password directly on this page. It was changed to email a one-time reset link instead, so that only the owner of the email account can change the password. Students were also blocked from resetting their own passwords (FORGOT-2).

## Known Issues

No known issues
