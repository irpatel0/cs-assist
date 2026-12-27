import sqlalchemy as sqla
from flask import abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy.orm import joinedload

from app import db
from app.decorators import role_required
from app.instructor import instructor_blueprint as bp_instructor
from app.instructor.instructor_forms import CourseForm, PositionForm, UpdateCourseForm
from app.main.models import Application, CourseSection, CourseTaken, Position, Student, assignedTerms


def owned_section(section_id):
    section = db.get_or_404(CourseSection, section_id)
    if section.instructor_id != current_user.id:
        abort(403)
    return section


def owned_position(position_id):
    position = db.get_or_404(Position, position_id, options=[joinedload(Position.course_section)])
    if position.course_section.instructor_id != current_user.id:
        abort(403)
    return position


def find_application(position, student_id):
    return db.first_or_404(position.applications.select().where(Application.student_id == student_id))


@bp_instructor.route('/instructor/create_course', methods=['GET', 'POST'])
@login_required
@role_required('Instructor')
def create_course():
    cform = CourseForm()
    if cform.validate_on_submit():
        check_created = db.session.scalars(
            sqla.select(CourseSection)
            .where(CourseSection.course_number == cform.course_number.data.number)
            .where(CourseSection.section == cform.section.data)
            .where(CourseSection.term == cform.year.data + cform.term.data)
        ).first()
        if (check_created is not None):
            flash('This course has already been created!')
            return redirect(url_for('main.index'))
        new_course = CourseSection(course_number = cform.course_number.data.number,
                            section = cform.section.data,
                            instructor_id = current_user.id,
                            term = cform.year.data + cform.term.data)
        db.session.add(new_course)
        db.session.commit()
        flash('The new course has successfully posted!')
        return redirect(url_for('main.index'))
    return render_template('createcourse.html', form=cform)


@bp_instructor.route('/instructor/<section_id>/create_position', methods=['GET', 'POST'])
@login_required
@role_required('Instructor')
def create_position(section_id):
    course_section = owned_section(section_id)
    pform = PositionForm()
    if pform.validate_on_submit():
        new_position = Position(
            section_id=section_id,
            num_SAs=pform.num_SAs.data,
            min_GPA=pform.min_GPA.data,
            min_grade=pform.min_grade.data
        )
        db.session.add(new_position)
        db.session.commit()
        flash('The new position has been successfully added!')
        return redirect(url_for('main.index'))
    return render_template('createposition.html', form=pform, section=course_section)


@bp_instructor.route('/instructor/student/<student_id>', methods=['GET'])
@login_required
@role_required('Instructor')
def student_profile(student_id):
    student = db.get_or_404(Student, student_id)
    applications = (
        sqla.select(Application.id)
        .join(Application.applied_to)
        .join(Position.course_section)
        .where(Application.student_id == student.id, CourseSection.instructor_id == current_user.id)
    )
    if not db.session.scalar(sqla.select(applications.exists())):
        abort(403)

    taken = student.courses_taken.select().options(joinedload(CourseTaken.course))
    return render_template('student_profile.html', student=student,
                           taken=db.session.scalars(taken).all(), taught=student.get_taught())


@bp_instructor.route('/applications/<position_id>', methods=['GET', 'POST'])
@login_required
@role_required('Instructor')
def view_allstudents(position_id):
    position = owned_position(position_id)
    assigned = (
        sqla.select(assignedTerms.c.student_id)
        .join(CourseSection, CourseSection.id == assignedTerms.c.coursesection_id)
        .where(CourseSection.term == position.course_section.term)
    )
    applicants = (
        position.applications.select()
        .options(joinedload(Application.applicant))
        .add_columns(Application.student_id.in_(assigned))
    )
    data = []
    for applicant, is_assigned in db.session.execute(applicants):
        student = applicant.applicant
        student_name = student.firstname + " " + student.lastname
        availability = "Assigned" if is_assigned else "Unassigned"
        data.append({'student_id': applicant.student_id,
                     'student_name': student_name,
                     'grade_acquired': applicant.grade_aquired,
                     'term_taken': applicant.term_taken,
                     'status': applicant.status,
                     'availability': availability,
                     'grade_point_average': student.gpa})

    return jsonify(data)


@bp_instructor.route('/coursesection/<cs_id>/update', methods=['GET', 'POST'])
@login_required
@role_required('Instructor')
def update_coursesection(cs_id):
    cs = owned_section(cs_id)
    ucf = UpdateCourseForm()

    if request.method == 'POST':
        if ucf.validate_on_submit():
            cs.course_number = ucf.course_number.data.number
            cs.section = ucf.section.data
            cs.term = ucf.year_taken.data + ucf.term_taken.data
            db.session.commit()
            flash('Your course section has been updated')
            return redirect(url_for('main.instructor_index'))
    elif request.method == 'GET':
        ucf.course_number.data = cs.course
        ucf.section.data = cs.section
        year = cs.term[:-1]
        term = cs.term[-1]
        ucf.year_taken.data = year
        ucf.term_taken.data = term
    else:
        pass
    return render_template('update_course_section.html', form=ucf)


@bp_instructor.route('/coursesection/<cs_id>/delete', methods=['GET', 'POST'])
@login_required
@role_required('Instructor')
def delete_coursesection(cs_id):
    cs = owned_section(cs_id)
    for student in db.session.scalars(cs.assigned_students.select()):
        cs.assigned_students.remove(student)
    if cs.position:
        for application in cs.position.get_applications():
            db.session.delete(application)
        db.session.delete(cs.position)
    db.session.delete(cs)
    db.session.commit()
    flash('Your course section has been deleted')
    return redirect(url_for('main.instructor_index'))


@bp_instructor.route('/position/<position_id>/student/<student_id>/accept', methods=['GET', 'POST'])
@login_required
@role_required('Instructor')
def accept_student(position_id, student_id):

    position = owned_position(position_id)
    approved_application = find_application(position, student_id)
    student = approved_application.applicant
    course_section = position.course_section

    if position.num_Assigned < position.num_SAs:
        if student.is_assigned_in(course_section.term):
            flash("Student has already been assigned an SA position in this term")
            return redirect(url_for('main.instructor_index'))
        approved_application.status = 'Approved'
        student.assigned_terms.add(course_section)
        if position.num_Assigned == position.num_SAs - 1:
            position.available = False
            db.session.execute(
                sqla.update(Application)
                .where(Application.position_id == position.id, Application.status != 'Approved')
                .values(status='Rejected')
            )
        # Record teaching experience for future recommendations.
        if not student.has_taught(course_section.course.id):
            student.taught.add(course_section.course)
        position.num_Assigned = position.num_Assigned + 1
        db.session.commit()
        flash('Student successfully assigned to SA position')
        return(redirect(url_for('main.instructor_index')))
    else:
        flash('This course already has maximum number of SAs!')
        return(redirect(url_for('main.instructor_index')))


@bp_instructor.route('/position/<position_id>/student/<student_id>/reject', methods=['GET', 'POST'])
@login_required
@role_required('Instructor')
def reject_student(position_id, student_id):

    position = owned_position(position_id)
    application = find_application(position, student_id)
    application.status = 'Rejected'
    db.session.commit()
    flash('Student application status updated to rejected')
    return redirect(url_for('main.instructor_index'))


@bp_instructor.route('/instructor/closedpositions', methods=['GET', 'POST'])
@login_required
@role_required('Instructor')
def view_closedpositions():
    sections, assigned = CourseSection.for_instructor(current_user.id)
    return render_template('closedpositions.html', coursesections=sections, assigned=assigned)
