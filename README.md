# CSAssist

CSAssist is a web application for the Computer Science department at WPI to recruit undergraduate student assistants (SAs) for courses and lab sections. This application aims to eliminate the manual process of applying for an SA position and processing applications.

Students who are interested in SA positions create accounts and enter their contact information as well as information about the courses they have taken. In addition, instructors are able to choose their student assistants among the students who are interested in their courses.

[Running the Project](#running-the-project) · [Testing](#testing) · [Project Documentation](#project-documentation)

## Demo

### Apply for an SA Position

Jordan Chen views the details of an open SA position for CS3733, Software Engineering, and applies for the position. The application shows up as pending under **My Applications**.

![Jordan Chen applying for an SA position for CS3733 and checking the status of the application](assets/student-demo.gif)

### View Student Applications and Assign an SA

Morgan Lee selects **View Applicants** for the same course section, views Jordan's profile and assigns Jordan to the SA position.

![Morgan Lee viewing the student applications for CS3733 and approving Jordan's application](assets/instructor-demo.gif)

## Features

### Student

- Create and edit a student profile.
- View the details of every open SA position.
- View recommended SA positions that match the student's profile.
- Apply for an open SA position and enter the grade received and the term the course was taken.
- Check which applications are approved, rejected or still pending.
- Withdraw pending applications for positions the student is no longer interested in.

### Instructor

- Create course sections and SA positions for a particular course.
- Specify the number of SAs needed, the minimum GPA and the minimum grade required for the course.
- View all the student applications for each course section taught by the instructor.
- Select a particular student to view the student's profile, the courses the student has taken and the courses the student has been an SA for previously.
- Assign students to an SA position or reject their applications.

Students can be assigned to multiple SA positions as long as the courses take place in different terms. Once the required number of SAs have been assigned to a course section, the remaining pending applications for that position are rejected.

## SA Position Recommendations

The web application uses a recommendation algorithm to split the open SA positions into **Recommended Positions** and **Other Open Positions**. A score is calculated for each position based on the student's profile and the requirements specified by the instructor.

| Criteria | Points |
| --- | ---: |
| The student's GPA meets the minimum GPA needed for the position. | 2 |
| The student has been an SA for the course previously. | 3 |
| The student has taken the course. | 2 |
| The grade received meets the minimum grade required for the course. | 2 |
| The student received an A in the course. | 2 |

Positions with a score greater than 7 are recommended to the student. Students can also apply for positions listed under **Other Open Positions**.

For example, Jordan meets the minimum GPA and grade requirements for both CS3733 and CS4341. Jordan received an A in CS3733 and has been an SA for the course previously. As a result, CS3733 receives a score of 11 and is recommended to Jordan. Jordan received a B in CS4341 and has not been an SA for the course, giving it a score of 6.

## Software Design

![CSAssist subsystems, authentication and database connections](assets/architecture.png)

The web application is divided into five subsystems. The flow starts with Auth for logging in, followed by Main for the home page and then Student or Instructor depending on the user's role.

| Subsystem | Purpose |
| --- | --- |
| [Auth](app/auth) | Handles login, logout, registration and authentication for both user roles. |
| [Main](app/main) | Handles the home page for both students and instructors, profile changes and SA position recommendations. |
| [Student](app/student) | Handles viewing the details of each SA position, applying for an SA position and withdrawing an application. |
| [Instructor](app/instructor) | Handles creating course sections and SA positions, application management and viewing student profiles. |
| [Errors](app/errors) | Displays error templates when some part of the application fails. |

In the [database model](app/main/models.py), Student and Instructor inherit from the User class. Each course can have multiple course sections. The Application model holds the information for applications created by students. It has a relationship with Student, which represents the student who created the application, and Position, which represents the position the application is for.

### Technologies Used

| Component | Technologies |
| --- | --- |
| Frontend | HTML, CSS, JavaScript, Bootstrap, Jinja2 |
| Backend | Python, Flask, Flask-WTF |
| Authentication | Flask-Login, Microsoft Azure Single Sign-On (SSO) |
| Database | SQLAlchemy, SQLite, PostgreSQL |
| Testing | unittest, pytest, Selenium |
| Deployment | Docker, Amazon EC2, Amazon RDS |

The application was originally deployed on AWS EC2 with PostgreSQL on Amazon RDS. The local version uses SQLite and includes sample students, instructors, course sections and applications.

## Running the Project

Clone the repository using the HTTPS URL under **Code** on GitHub. Replace `<repository-url>` with that URL. The following commands create a virtual environment using Python 3.12.

```sh
git clone <repository-url> csassist
cd csassist
python -m venv .venv
```

Activate the virtual environment, install the dependencies, and run the application.

```sh
python -m pip install -r requirements.txt
python -m flask --app csassist run
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). The first time the application is run, it creates `csassist.db` and adds the sample data. Changes made to the database are saved between runs.

### Demo Accounts

| User | Name | Username | Password |
| --- | --- | --- | --- |
| Student | Jordan Chen | `student` | `123` |
| Instructor | Morgan Lee | `teacher` | `123` |

To follow along with the demo, sign in as the student and apply for CS3733. Log out and sign in as the instructor to view the application. Once the instructor assigns Jordan to the position, sign back in as the student to view the updated application status.

These accounts are for the local demo only. Docker, an AWS account and a `.env` file are not required to run the demo. To use a separate database or configure Azure SSO, see [.env.example](.env.example). Sample data is only added when `DATABASE_URL` is unset or empty and there are no users or courses in the database.

## Testing

Run the model and route tests from the project directory.

```sh
python -m pytest tests/test_models.py tests/test_routes.py
```

The Selenium tests follow a student and an instructor through registration, login, creating a course section and an SA position, applying for the position, assigning the student and viewing the student's profile.

```sh
python -m pytest tests/test_selenium.py
```

Run the Selenium tests together in the order they appear in the file. The tests start a Flask server and use a temporary SQLite database. Chrome is required and Selenium Manager may need an internet connection to download the corresponding ChromeDriver.

## Project Structure

| Directory | Contents |
| --- | --- |
| [app](app) | Flask subsystems, database models, forms, templates and sample data |
| [assets](assets) | Student and instructor demos and architecture diagram |
| [docs](docs) | Requirements, use cases, design document and UML diagrams |
| [tests](tests) | Model, route and Selenium tests |

## Project Documentation

The following documents were prepared during the development of CSAssist for CS 3733.

- [Software Requirements and Use Cases](docs/requirements.md) includes the customers, users and stakeholders, user stories, use cases and user interface designs.
- [Project Design Document](docs/design.md) includes the database model, subsystems and interfaces, subsystem routes and user interfaces. The database model provides information about the tables involved, fields in each table, foreign and primary keys, any association table, and multiplicity and interactions between tables.

## Contributions

CSAssist was developed by Team Alpha for CS 3733 - Software Engineering at Worcester Polytechnic Institute in 2024.

### [Sai Teja Sunku](https://github.com/SaiTeja6304)

- Set up the Flask application and its blueprints and implemented the User, Student and Instructor models.
- Implemented login, logout, profile editing and Azure SSO for students and instructors.
- Added the functionality for instructors to view applicants and update or delete course sections.
- Wrote route and Selenium tests and set up the GitHub Actions workflow.

### [Achintya Sanjay](https://github.com/asanjay3)

- Worked on the UML component diagram and added validation for the student and instructor registration forms.
- Implemented the functionality for instructors to assign students to SA positions or reject their applications and for students to view their application status.
- Added a page for closed course sections and wrote tests for the instructor routes and database models.
- Worked on the AWS deployment and integrated Azure SSO with the deployed application.

### [Ishaan Patel](https://github.com/irpatel0)

- Worked on the database model and UML diagram, including the many-to-many relationship between Student and Course.
- Implemented the Application and CourseTaken models and the functionality for students to apply for SA positions and withdraw pending applications.
- Added forms and routes for creating course sections and SA positions and restricted access to instructor routes based on the user's role.
- Implemented sorting by recommendation score, incorporated the grade received in the course into the score and wrote tests for the database models.
- Added support for students to be assigned to multiple SA positions in different terms.

### [Jake Grier](https://github.com/JDGrier)

- Implemented the Course, CourseSection and Position models and worked on the user interface designs.
- Added the list of open SA positions for students and the functionality for instructors to view their course sections and student profiles.
- Updated the student registration form to record courses taken, grades received and previous SA experience for use in position recommendations.
- Added the functionality to fill in the grade received when applying for a position and wrote tests for the recommendation score and withdrawing an application.
