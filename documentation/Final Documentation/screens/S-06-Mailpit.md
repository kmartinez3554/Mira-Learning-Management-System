## Purpose

Mailpit is a local test email inbox. Mira sends all of its emails, such as password reset links and notification copies, to Mailpit so they can be viewed during development and demos without sending real email.

## Route and Access

Route: http://localhost:8025/

Shortcut: http://localhost:8000/mail redirects to Mailpit.

Access: Anyone using the machine that is running Mira can open Mailpit. It does not use Mira accounts or roles.

## Screenshots

### Mailpit Inbox
![Mailpit Inbox](S-06-Mailpit-Inbox.png)

### Phone View (375px)
![Phone View](S-06-Mailpit-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Inbox | Lists every email Mira has sent, newest first, with the sender, recipient, subject, and a preview. | None |
| Email Message | Opens the full email, including any links. | None |
| Reset Link in Email | Opens the S-05 Reset Password page for that account. | Link must be valid and unused. |
| "View it in Mira" Link in Email | Opens the related page in Mira for a notification email. | User must be logged in and have access to the course. |
| Search Mailbox | Searches emails by recipient, subject, or text. | None |
| Mark All Read | Marks every email as read. | None |
| Delete All | Deletes every email in the inbox. | None |
| Mailpit Link (Mira footer) | Opens Mailpit in a new tab from any Mira page. | None |

## Data

Tables: None in Mira's database. Mailpit keeps its own message store. See [schema.md](../schema.md).

Mailpit runs as its own Docker container (mira_mailpit). Mira sends email to it over SMTP at host mailpit, port 1025, from "Mira <no-reply@mira.local>".

Mira sends two kinds of email:

- Password reset links, with the subject "Reset your Mira password"
- A copy of every notification, with the subject "Mira: {notification title}" and a "View it in Mira" link

Mailpit does not read or change Mira's database.

## Navigation

Users arrive at Mailpit from the Mailpit link in Mira's footer, by going to http://localhost:8000/mail, or by opening http://localhost:8025 directly.

From Mailpit, users can navigate to:

- S-05-Reset Password (from a reset email)
- S-29-Notifications or other course pages (from a notification email)

## Changes since the proposal

The container was renamed to mira_mailpit so it doesn't clash with other projects' Mailpit containers, and the /mail shortcut and footer link were added.

## Known Issues

Mailpit is a development tool only. Emails are not delivered to real inboxes, and the inbox is cleared when the Mailpit container is recreated.
