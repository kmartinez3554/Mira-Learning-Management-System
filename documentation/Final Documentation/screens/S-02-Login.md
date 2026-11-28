## Purpose

To allow users a login portal that takes email and password and redirects the user to their dashboard if credentials are correct.

## Route and Access

Route: http://localhost:8000/login

Access: Anyone can access the landing page, including
users who are logged in and users who are not logged in.

There are no role restrictions for this page.

## Screenshots

### Login Page
![alt text](image-1.png)
![alt text](image-5.png)

### Invalid Credentials
![alt text](image-3.png)
![alt text](image-6.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Email Field | Allows the user to enter their email. | Required |
| Password Field | Allows the user to enter their password. | Required |
| Log in Button | Logs the user into Mira. | Checks if the email and password are correct. |
| Create an Account Link | Redirects the user to the account creation page. | None |
| Reset it Link | Redirects the user to the forgot password page. | None |
| Back to Landing Page Link | Redirects the user to the landing page. | None |
| Mira Logo | Returns the user to the landing page. | None |
| Landing Link | Returns the user to the landing page. | None |
| Administration Link | Takes the user to the administration page. | Administrator authentication required. |
| Mailpit Link | Takes the user to Mailpit. | None |

## Data

The login page reads from the database table 'accounts_user' to verify the user's email and password. Upon successful authentication, a session is created and user is redirected to course dashboard. If the email or password is entered incorrectly a helpful message appears letting the user know. 

## Navigation

Users arrive at the login page when they first visit Mira or click on the Login button.

From the login page, users can navigate to:

- S-01-Landing Page
- S-03-Account Creation
- S-04-Forgot Password
- S-06-Mailpit
- Administration page

## Changes since the proposal

No Changes

## Known Issues

No known issues