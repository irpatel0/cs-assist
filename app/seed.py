from app import db
from app.main.models import (
    Application,
    Course,
    CourseSection,
    CourseTaken,
    Instructor,
    Position,
    Student,
    User,
)


def seed_demo():
    if db.session.scalar(db.select(User.id)) or db.session.scalar(db.select(Course.id)):
        return

    catalog = {
        'CS1101': 'Introduction To Program Design',
        'CS2102': 'Object-Oriented Design Concepts',
        'CS2223': 'Algorithms',
        'CS2303': 'Systems Programming Concepts',
        'CS3013': 'Operating Systems',
        'CS3133': 'Foundations Of Computer Science',
        'CS3431': 'Database Systems I',
        'CS3733': 'Software Engineering',
        'CS4341': 'Introduction To Artificial Intelligence',
        'CS4241': 'Webware: Computational Technology For Network Information Systems',
        'CS4342': 'Machine Learning',
        'CS4433': 'Big Data Management and Analytics',
    }
    courses = {number: Course(number=number, title=title) for number, title in catalog.items()}
    db.session.add_all(courses.values())

    instructors = [('teacher', 'Morgan', 'Lee', None), ('rivera', 'Alex', 'Rivera', None)]
    students = [
        ('student', 'Jordan', 'Chen', 3.8),
        ('avery', 'Avery', 'Shah', 3.6),
        ('sam', 'Sam', 'Brooks', 3.3),
        ('casey', 'Casey', 'Park', 3.9),
        ('taylor', 'Taylor', 'Reed', 3.5),
    ]
    users = {}
    for i, (username, first, last, gpa) in enumerate(instructors + students, start=1):
        if gpa is not None:
            user = Student(gpa=gpa, graduation_date='2027')
        else:
            user = Instructor()
        user.username = username
        user.firstname = first
        user.lastname = last
        user.email = f'{username}@example.com'
        user.wpi_id = f'{900000000 + i}'
        user.phone = f'50855501{i:02d}'
        user.set_password('123')
        db.session.add(user)
        users[username] = user

    positions = {}
    for number, term, instructor, capacity in [
        ('CS3733', '2027C', 'teacher', 2),
        ('CS4341', '2027D', 'rivera', 1),
        ('CS2102', '2027D', 'teacher', 2),
        ('CS2223', '2027C', 'teacher', 1),
        ('CS1101', '2026B', 'teacher', 1),
    ]:
        section = CourseSection(course=courses[number], section='01', term=term,
                                professor=users[instructor])
        position = Position(course_section=section, num_SAs=capacity, num_Assigned=0,
                            min_GPA=3.0, min_grade='B')
        db.session.add(position)
        positions[number] = position

    # One recommended position and one other opening for the demo student.
    student = users['student']
    student.taught.add(courses['CS3733'])
    db.session.add(CourseTaken(student=student, course=courses['CS3733'], grade='A'))
    db.session.add(CourseTaken(student=student, course=courses['CS4341'], grade='B'))

    for username, number, grade, status in [
        ('student', 'CS1101', 'A', 'Approved'),
        ('student', 'CS2102', 'B', 'Pending'),
        ('student', 'CS2223', 'B', 'Rejected'),
        ('avery', 'CS3733', 'A', 'Pending'),
        ('sam', 'CS3733', 'B', 'Pending'),
        ('casey', 'CS2102', 'A', 'Approved'),
        ('taylor', 'CS2223', 'A', 'Pending'),
    ]:
        student = users[username]
        position = positions[number]
        db.session.add(CourseTaken(student=student, course=courses[number], grade=grade))
        db.session.add(Application(applicant=student, applied_to=position, grade_aquired=grade,
                                   term_taken='2025A', status=status))
        if status == 'Approved':
            student.assigned_terms.add(position.course_section)
            student.taught.add(courses[number])
            position.num_Assigned += 1
            position.available = position.num_Assigned < position.num_SAs

    db.session.commit()
