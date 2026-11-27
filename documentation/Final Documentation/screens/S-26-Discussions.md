## Purpose

The Discussions page allows teachers and students to view discussion posts for a course. Teachers can create discussions, and students can view and reply to published posts.
## Route and Access

http://localhost:8000/discussions/{course_id}/

## Screenshots
### Discussions Page
![Discussions Page](S-26-Discussions.png)

### Mobile View

![Discussions Mobile View](S-26-Discussions-Mobile.png)

## Elements and Action
| Element | Action | Validation |
|---|---|---|
| Discussions List | Displays discussion posts for the course. | Students can only see published discussions. |
| Discussion Title | Opens the selected discussion. | User must have access to the course. |
| New Discussion Button | Takes teachers to the discussion creation page. | Only available to teachers. |
| Published Status | Shows whether a discussion is published or a draft. | Drafts are not visible to students. |
| Read/Unread Indicator | Shows whether a discussion has been viewed. | Based on the user's reading activity. |
## Data
The Discussions page displays posts stored in the discussions database tables.

Each discussion is associated with a course and includes a title, description, publication status, and creation information.

The page also tracks whether users have read discussion posts.

## Navigation
Users can access Discussions from the course dashboard.

From the Discussions page, users can navigate to:

- S-10-Course Dashboard
- S-27-Create Discussions
- S-28-View Discussion

## Changes since the proposal

No Changes

## Known Issues

No known issues