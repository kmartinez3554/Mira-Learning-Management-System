## Purpose
The Create Discussions page allows teachers to create new discussion posts for their courses. Teachers can save discussions as drafts or publish them for students to view and reply to.
## Route and Access

http://localhost:8000/discussions/{course_id}/new/

Access: Teachers can access this page to create discussions.

Students and graders cannot create discussion posts.
## Screenshots
![Create Discussion](S-27-Create-Discussion.png)

### Mobile View

![Create Discussion Mobile View](S-27-Create-Discussion-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Title Field | Allows teachers to enter a discussion title. | Required field. |
| Description Field | Allows teachers to enter the discussion content. | Required field. |
| Attachment Upload | Allows teachers to attach a file to the discussion. | Optional field. |
| Save Draft Button | Saves the discussion without publishing it. | Required fields must be valid. |
| Publish Button | Publishes the discussion for students to view. | Required fields must be valid. |
| Cancel Button | Returns to the Discussions page without saving. | None. |

## Data
The Create Discussions page saves new discussion posts in the discussions database.

Each discussion is associated with a course and stores its title, description, attachment, publication status, and creation date.

Only published discussions are visible to students.

## Navigation
Teachers can access this page from the Discussions page by selecting New Discussion.

From the Create Discussions page, teachers can navigate to:

- S-26-Discussions
- S-28-View Discussion

## Changes since the proposal

No Changes

## Known Issues

No known issues