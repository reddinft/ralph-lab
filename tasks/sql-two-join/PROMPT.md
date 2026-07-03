# SQL Two-Table Join

Write SQL queries using:

```sql
CREATE TABLE students (id INT, name VARCHAR, email VARCHAR, enrollment_date DATE, gpa DECIMAL);
CREATE TABLE courses (id INT, title VARCHAR, credits INT, instructor VARCHAR, department VARCHAR);
CREATE TABLE enrollments (student_id INT, course_id INT, grade VARCHAR, enrolled_at TIMESTAMP);
```

Q1) List all students with their enrolled course titles.
Q2) Find students enrolled in 'Introduction to Algorithms'.
Q3) Each student's name, GPA, and number of courses enrolled.
Q4) Courses with no enrolled students.
Q5) Instructor name and student count per course, ordered by count DESC.

Write Q1–Q5 to `queries.sql`. Then output TASK_COMPLETE.
