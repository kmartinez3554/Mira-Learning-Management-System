## Purpose

The Reset Password page lets a teacher or grader choose a new password after opening the one-time link emailed from the Forgot Password page. After saving, the user is logged in and taken to their courses.

## Route and Access

Route: http://localhost:8000/reset-password/{uid}/{token}

Example: http://localhost:8000/reset-password/Mg/{token}

Access: Only someone with a valid, unused reset link can set a new password. The link is only emailed to active teacher and grader accounts. An invalid, already used, or expired link shows a "Link expired" message instead of the form.

## Screenshots

### Set a New Password
![Set a New Password](S-05-Reset-Password.png)

### Phone View (375px)
![Phone View](S-05-Reset-Password-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Account Email Field | Shows which account the password is being reset for. | Read only. |
| New Password Field | Allows the user to enter a new password. | Required. Must pass Django's password rules (length, not too common, not all numbers, not too similar to the user's details). |
| Confirm Password Field | Allows the user to retype the new password. | Required. Must match the New Password field. |
| Save Button | Saves the new password, logs the user in, and redirects to the course list. | Both fields must be valid. |
| Link Expired Message | Tells the user the link is invalid or has expired. | Shown when the link's token is invalid, used, or expired. |
| Request a New Link Button | Takes the user back to the Forgot Password page. | None |
| Mira Logo | Returns the user to the landing page. | None |
| Landing Link | Returns the user to the landing page. | None |
| Administration Link | Takes the user to the administration page. | Administrator authentication required. |
| Mailpit Link | Opens Mailpit in a new tab. | None |

## Data

Tables: Reads and writes `accounts_user` (password hash). Also uses `django_session` for the login. See [schema.md](../schema.md).

The page decodes the user ID from the link and checks the token with Django's password reset token generator. On a valid save, the user's password hash is updated in the users table and a login session is created.

Changing the password invalidates the token, so each link can only be used once.

## Navigation

Users arrive at the Reset Password page by clicking the link in the "Reset your Mira password" email in Mailpit.

From the Reset Password page, users can navigate to:

- S-07-Home (after saving a new password)
- S-04-Forgot Password (from an expired link)
- S-01-Landing
- S-06-Mailpit
- Administration page

## Changes since the proposal

The proposal described resetting a password without email verification. It was changed so the reset happens only through a one-time token link sent by email, and the user is logged in automatically after saving.

## Known Issues

No known issues
