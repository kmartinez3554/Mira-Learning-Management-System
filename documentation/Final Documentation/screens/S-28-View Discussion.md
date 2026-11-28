## Purpose
The View Discussion page allows teachers and students to read discussion posts and view replies. Students can also respond to published discussions, while teachers can manage their posts.
## Route and Access
Access: Teachers and students enrolled in the course can view discussions.

Students can only view published discussions. Graders cannot access this page.
http://localhost:8000/discussions/{course_id}/{discussion_#}/

## Screenshots
### View Discussion

![View Discussion](S-28-View-Discussion.png)

### Mobile View

![View Discussion Mobile View](S-28-View-Discussion-Mobile.png)

### Edit Discussion

![Edit Discussion](S-28-Edit-Discussion.png)

## Elements and Action
| Element | Action | Validation |
|---|---|---|
| Discussion Title | Displays the title of the discussion. | None. |
| Discussion Content | Displays the discussion description and any attachments. | User must have access to the discussion. |
| Replies Section | Displays replies from students. | Only authorized users can view replies. |
| Reply Field | Allows students to enter a response. | Reply cannot be empty. |
| Submit Reply Button | Posts the student's reply. | User must have permission to reply. |
| Edit Discussion Button | Allows teachers to edit a discussion post. | Only authorized teachers can edit. |
| Publish/Unpublish Button | Allows teachers to change a discussion's visibility. | Only authorized teachers can change publication status. |

## Data
The View Discussion page displays information from the discussion and reply records.

Each discussion is connected to a course and stores its title, description, attachments, and publication status.

Student replies and read/unread activity are also stored in the database.
## Navigation
Users can access this page by selecting a discussion from the Discussions page.

From the View Discussion page, users can navigate to:

- S-10-Course Dashboard
- S-26-Discussions
- S-27-Create Discussions (teachers)

Teachers can also access the Edit Discussion form from this page.
## Changes since the proposal

No Changes

## Known Issues

No known issues