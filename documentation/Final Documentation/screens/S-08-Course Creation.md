## Purpose
The course creation page allows teachers to create new courses in Mira and enter the course information.
## Route and Access
Access: Teachers can access this page to create courses. Students cannot create courses.

http://localhost:8000/courses/create/

## Screenshots
![Course Creation Form](S-08-Course-Creation-Form.png)

### Mobile View

![Course Creation Mobile View](S-08-Course-Creation-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Course Name | Allows teachers to enter the course name. | Required field. |
| Course Code | Allows teachers to enter a course code. | Must follow the form's requirements. |
| Description | Allows teachers to describe the course. | Optional if allowed by the form. |
| Start Date | Sets the course start date. | Must be a valid date. |
| End Date | Sets the course end date. | Must be a valid date. |
| Course Color | Allows teachers to select a color for the course. | Must be one of the available colors. |
| Create Course Button | Creates the course using the entered information. | Required information must be valid. |

## Data
The course creation page saves course information in the `courses_course` table.

The course is automatically associated with the teacher who created it.
## Navigation
Teachers can access course creation from the My Courses page.

From the course creation page, teachers can navigate to:

- S-07-Home
- S-10-Course Dashboard (after creating a course)
## Changes since the proposal
Added course color selection as part of the UI improvements.
## Known Issues

No known issues