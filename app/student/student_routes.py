import sqlalchemy as sqla
from flask import flash, jsonify, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.orm import joinedload

from app import db
from app.decorators import role_required
from app.main.models import Application, CourseSection, CourseTaken, Position
from app.student import student_blueprint as bp_student
from app.student.student_forms import ApplyForm


@bp_student.route("/positions/<position_id>/details", methods=["GET", "POST"])
@login_required
@role_required('Student')
def view_SA_details(position_id):
    thePosition = db.get_or_404(
        Position, position_id, options=[joinedload(Position.course_section).joinedload(CourseSection.professor)]
    )
    instructor = thePosition.course_section.professor
    instructor_name = instructor.firstname + " " + instructor.lastname
    return jsonify(
        {
            'num_SAs': thePosition.num_SAs,
            'available': thePosition.available,
            'min_GPA': thePosition.min_GPA,
            'min_grade': thePosition.min_grade,
            'date_posted': thePosition.timestamp,
            'instructor': instructor_name,
        }
    )


@bp_student.route('/positions/<position_id>/apply', methods=['GET', 'POST'])
@login_required
@role_required('Student')
def apply_course(position_id):

    course_position = db.get_or_404(
        Position, position_id, options=[joinedload(Position.course_section).joinedload(CourseSection.course)]
    )
    course_section = course_position.course_section
    course = course_section.course
    if current_user.applied_to(course_position.id):
        flash('You have already applied for this course!')
        return redirect(url_for('main.index'))
    if current_user.is_assigned_in(course_section.term):
        flash('You have already been accepted to a course during this term!')
        return redirect(url_for('main.index'))
    if (course_position.num_Assigned >= course_position.num_SAs):
        flash('This course is already full!')
        return redirect(url_for('main.index'))
    taught_course = current_user.has_taught(course.id)
    check_taken = db.session.scalar(current_user.courses_taken.select().where(CourseTaken.course_id == course.id))
    if (check_taken is not None):
        aform = ApplyForm(grade = check_taken.grade)
    else:
        aform = ApplyForm()
    if aform.validate_on_submit():
        new_application = Application(
                            student_id = current_user.id,
                            position_id = position_id,
                            grade_aquired = aform.grade.data,
                            term_taken = aform.year_taken.data + aform.term_taken.data)

        if (check_taken is None):
            new_course_taken = CourseTaken(
                                student_id = current_user.id,
                                course_id = course.id,
                                grade = aform.grade.data)
            db.session.add(new_course_taken)
        else:
            check_taken.grade = aform.grade.data

        db.session.add(new_application)
        db.session.commit()
        flash('You have successfully applied for the course!')
        return redirect(url_for('main.index'))
    if check_taken is None:
        return render_template(
            'applycourse.html',
            form=aform,
            position=course_position,
            section=course_section,
            taken=False,
            taught=taught_course,
        )
    else:
        return render_template(
            'applycourse.html',
            form=aform,
            position=course_position,
            section=course_section,
            taken=check_taken,
            taught=taught_course,
        )


@bp_student.route('/positions/<position_id>/withdraw', methods=['GET', 'POST'])
@login_required
@role_required('Student')
def withdraw_course(position_id):
    application = db.session.scalars(sqla.select(Application).where(
        Application.student_id == current_user.id, Application.position_id == position_id)).first()
    db.session.delete(application)
    db.session.commit()
    flash('You have successfully withdrawn your application.')
    return redirect(url_for('main.index'))
