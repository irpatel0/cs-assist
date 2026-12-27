import sqlalchemy as sqla
from flask import flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy.orm import joinedload

from app import db
from app.decorators import role_required
from app.main import main_blueprint as bp_main
from app.main.forms import InstructorEditForm, StudentEditForm
from app.main.models import Course, CourseSection, Position


@bp_main.route('/', methods=['GET'])
@bp_main.route('/index', methods=['GET'])
@login_required
def index():
    return redirect(url_for('auth.login'))


@bp_main.route('/student_index', methods=['GET'])
@login_required
@role_required('Student')
def student_index():
    query = (
        sqla.select(Position)
        .options(joinedload(Position.course_section).joinedload(CourseSection.course))
        .order_by(Position.timestamp.desc())
    )
    positions = db.session.scalars(query).all()
    applications = db.session.scalars(current_user.student_applications.select())
    applied_positions = {application.position_id: application for application in applications}
    taught_ids = {course.id for course in current_user.get_taught()}
    grades = {record.course_id: record.grade for record in current_user.get_taken()}
    scores = {position: position.recommendation_score(current_user, taught_ids, grades) for position in positions}
    recommended_positions = sorted(
        (position for position in positions if scores[position] > 7),
        key=scores.get,
        reverse=True,
    )

    return render_template(
        'student_index.html',
        positions=positions,
        applied=applied_positions,
        recommended=recommended_positions,
    )


@bp_main.route('/instructor_index', methods=['GET'])
@login_required
@role_required('Instructor')
def instructor_index():
    sections, assigned = CourseSection.for_instructor(current_user.id)
    return render_template('instructor_index.html', coursesections=sections, assigned=assigned)


@bp_main.route('/user/student/editprofile', methods=['GET', 'POST'])
@login_required
@role_required('Student')
def student_edit_profile():
    eform = StudentEditForm()
    if request.method == 'POST':
        if eform.validate_on_submit():
            current_user.firstname = eform.first_name.data
            current_user.lastname = eform.last_name.data
            current_user.wpi_id = eform.wpi_id.data
            current_user.email = eform.email.data
            current_user.phone = eform.phone.data
            current_user.set_password(eform.password.data)
            current_user.gpa = eform.GPA.data
            current_user.graduation_date = eform.graduation_date.data
            for t in current_user.get_taught():
                current_user.taught.remove(t)
            for t in eform.courses_taught.data:
                current_user.taught.add(t)
            db.session.add(current_user)
            db.session.commit()
            flash('Your profile has been updated')
            return redirect(url_for('main.index'))
    elif request.method == 'GET':
        eform.first_name.data = current_user.firstname
        eform.last_name.data = current_user.lastname
        eform.wpi_id.data = current_user.wpi_id
        eform.email.data = current_user.email
        eform.phone.data = current_user.phone
        eform.GPA.data = current_user.gpa
        eform.graduation_date.data = current_user.graduation_date
        for t in current_user.get_taught():
            eform.courses_taught.data.append(t)
    else:
        pass
    return render_template('student_edit_profile.html', eform=eform)


@bp_main.route('/user/instructor/editprofile', methods=['GET', 'POST'])
@login_required
@role_required('Instructor')
def instructor_edit_profile():
    eform = InstructorEditForm()
    if request.method == 'POST':
        if eform.validate_on_submit():
            current_user.firstname = eform.first_name.data
            current_user.lastname = eform.last_name.data
            current_user.wpi_id = eform.wpi_id.data
            current_user.email = eform.email.data
            current_user.phone = eform.phone.data
            current_user.set_password(eform.password.data)
            db.session.add(current_user)
            db.session.commit()
            flash('Your profile has been updated')
            return redirect(url_for('main.index'))
    elif request.method == 'GET':
        eform.first_name.data = current_user.firstname
        eform.last_name.data = current_user.lastname
        eform.wpi_id.data = current_user.wpi_id
        eform.email.data = current_user.email
        eform.phone.data = current_user.phone
    else:
        pass
    return render_template('instructor_edit_profile.html', eform=eform)


@bp_main.route('/courses', methods=['GET'])
def get_courses():
    # Fetch courses from the database
    try:
        courses = db.session.scalars(sqla.select(Course).order_by(Course.number)).all()
        return jsonify([
            {"id": course.id, "number": course.number, "title": course.title} for course in courses
        ])
    except Exception as e:
        return jsonify({"error": str(e)}), 500  # Return error as JSON for easier debugging
