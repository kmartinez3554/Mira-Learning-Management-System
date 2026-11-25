## Purpose

The landing page is designed for users to learn about what Mira is and what it does as well as links to login for current users or to create an account. 

## Route and Access

Route: http://localhost:8000/

Access: Anyone can access the landing page, including users who are logged in and users who are not logged in.

There are no role restrictions for this page.

## Screenshots

![alt text](image.png)
![alt text](image-2.png)

### When user logged in -

![alt text](image-4.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Mira Logo | Returns the user to the landing page. | None |
| Login Button | Takes the user to the login page. | None |
| Create an Account Button | Takes the user to the account creation page. | None |
| Landing Link | Returns the user to the landing page. | None |
| Administration Link | Takes the user to the administration page. | Administrator authentication required. |
| Mailpit Link | Takes the user to Mailpit. | None |

## Data

The landing page displays static information about Mira and does not directly create, update, or delete any database records. The page uses the current user's authentication status to determine which navigation options are displayed.

## Navigation

Users arrive at the landing page when they first visit Mira or select the Landing link.

From the landing page, users can navigate to:

- S-02-Login
- S-03-Account Creation
- S-06-Mailpit
- Administration page

Users who are already logged in can access additional navigation.

From the landing page, authenticated users can navigate to:

- S-10-Course Dashboard

## Changes since the proposal

No Changes

## Known Issues

No known issues