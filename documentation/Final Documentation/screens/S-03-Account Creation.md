## Purpose
The account creation page allows new users to register for Mira by entering their personal information and creating a password.
## Route and Access
Access: Anyone who is not logged in can access the registration page.

Users do not need an existing account to register.

http://localhost:8000/register

## Screenshots

### Registration Form
![Registration Form](S-03-Registration-Form.png)

### Registration Validation
![Registration Validation](S-03-Registration-Validation.png)
### Mobile View

![Registration Mobile View](S-03-Registration-Mobile.png)
## Elements and Action

| Element | Action | Validation |
|---|---|---|
| First Name Field | Allows users to enter their first name. | Required field. |
| Last Name Field | Allows users to enter their last name. | Required field. |
| Email Field | Allows users to enter their email address. | Must be a valid email and not already registered. |
| Password Field | Allows users to create a password. | Must meet password requirements. |
| Confirm Password Field | Allows users to confirm their password. | Must match the original password. |
| Create Account Button | Submits the registration form. | All fields must be valid. |
| Login Link | Takes users to the login page. | None |

## Data
The account creation page collects the user's first name, last name, email, and password. This information is stored in the accounts_user table after successful registration.

Passwords are stored securely using hashing instead of plain text.
## Navigation
Users can access the registration page from the landing page or login page.

From the account creation page, users can navigate to:

S-01-Landing

S-02-Login

After successfully registering, users can log in to access Mira.
## Changes since the proposal

No Changes

## Known Issues

No known issues