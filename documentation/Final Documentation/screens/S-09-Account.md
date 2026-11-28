## Purpose

The Account page lets a logged-in user view their account details, including their role, and update their name, email, and profile picture.

## Route and Access

Route: http://localhost:8000/account

Access: Any logged-in user (teacher, student, or grader) can view and edit their own account. Users who are not logged in are redirected to the login page.

Users can only see and edit their own account. The role can't be changed from this page.

## Screenshots

### Account Page
![Account Page](S-09-Account.png)

### Phone View (375px)
![Phone View](S-09-Account-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Profile Picture / Initials | Shows the user's profile picture, or their initials if none is uploaded. | None |
| Name, Email, and Role | Shows the user's current details. The role appears as a badge (Teacher, Student, or Grader). | Read only. |
| First Name Field | Allows the user to change their first name. | None |
| Last Name Field | Allows the user to change their last name. | None |
| Email Field | Allows the user to change their email. | Must be a valid email. Must not already belong to another account (not case sensitive). |
| Profile Picture Field | Allows the user to upload, replace, or clear a profile picture. | Must be an image file. Optional. |
| Save Changes Button | Saves the changes and shows "Your account information was updated." | All fields must be valid. |
| Back to My Courses Button | Returns the user to the course list. | None |
| My Account Menu | Opens from the header on any page and links to Account and Log out. | User must be logged in. |
| Mira Logo / Landing / Administration / Mailpit Links | Shared header and footer navigation. | Administration requires administrator authentication. |

## Data

Tables: Reads and writes `accounts_user`. See [schema.md](../schema.md).

The page reads the logged-in user's record from the users table. Saving updates the first name, last name, email, and profile picture on that same record.

Emails are stored in lowercase and must be unique across all accounts. Profile pictures are saved in the media volume under profile_pictures/.

## Navigation

Users arrive at the Account page from My Account → Account in the header.

From the Account page, users can navigate to:

- S-07-Home
- S-01-Landing
- S-06-Mailpit
- Administration page

## Changes since the proposal

The role badge was added, and the role was made read-only on this page, so users can see their role but can't change it themselves.

## Known Issues

The header shows the user's first name ("Hi, {first name}") but not their profile picture.
