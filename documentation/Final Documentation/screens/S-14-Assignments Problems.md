## Purpose

The Assignment Problems page lets a teacher see the problems in an assignment, remove problems while it is still a draft, and create the student assignment file and the teacher's answer key from those problems.

## Route and Access

Route: http://localhost:8000/courses/{course_id}/assignments/{assignment_#}/problems/

Access: Only the course's teacher. Students, graders, and other teachers are redirected to the course list.

## Screenshots

### Draft Assignment with Problems
![Draft Assignment with Problems](S-14-Assignment-Problems.png)

### Phone View (375px)
![Phone View](S-14-Assignment-Problems-Mobile.png)

## Elements and Action

| Element | Action | Validation |
|---|---|---|
| Back to Assignments Link | Returns to S-13 Assignments. | None |
| Assignment Header | Shows the title, course, section, points, and due date. | None |
| Add Problems Button | Takes the teacher to the question bank to add more problems. | Draft assignments only. |
| Print Button | Prints the problem list. | None |
| Download Assignment Button | Downloads the student assignment file. | Only shown once the file exists. |
| Download Answer Key Button | Downloads the teacher-only answer key. | Only shown once the file exists. Course teacher only. |
| Create / Re-create Assignment Files Button | Creates the numbered student assignment file and the answer key file from the problems. Replaces any file already attached. | Draft assignments only. At least one problem required. |
| Problem List | Numbered list of problems, each showing the example question, topic, problem type, and difficulty. | None |
| Remove Button | Removes a problem from the assignment. | Draft assignments only. |
| Status Messages | Confirms "Problem removed" or "Assignment and answer key files created," or warns "Add at least one problem before creating files." | None |

## Data

Tables: Reads `assessments_assignment`, `question_bank_assignmentquestion`, `question_bank_questiontemplate`, `question_bank_templatevariation`. Writes `question_bank_assignmentquestion` (remove) and `assessments_assignment` (attachment and answer_key files). See [schema.md](../schema.md).

The page reads the assignment's linked problems from the AssignmentQuestion table along with each question template and its first variation.

- Remove deletes the AssignmentQuestion link. The question template itself stays in the question bank.
- Create Assignment Files generates two files. The student file (with numbered questions and no answers) is saved as the assignment's attachment, and the answer key is saved in the assignment's answer_key field.

## Navigation

Users arrive at the Assignment Problems page from the Problems button on an assignment card in S-13 Assignments.

From the Assignment Problems page, users can navigate to:

- S-13-Assignments
- S-31-Question Bank (Add Problems)

## Changes since the proposal

No Changes

## Known Issues

Once an assignment is published, its problems are read only and the files can't be re-created. To change them, unpublish the assignment first.
