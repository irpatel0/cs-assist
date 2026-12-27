import identity.web
import sqlalchemy as sqla
from flask import abort, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app import db
from app.auth import auth_blueprint as bp_auth
from app.auth.auth_forms import (
    InstructorRegistrationForm,
    LoginForm,
    SSO_InstructorRegistrationForm,
    SSO_StudentRegistrationForm,
    StudentRegistrationForm,
)
from app.decorators import session_required
from app.main.models import Course, CourseTaken, Instructor, Student, User
from config import Config as appconfig

ssoauth = None
if appconfig.SSO_ENABLED:
    ssoauth = identity.web.Auth(
        session=session,
        authority=appconfig.AUTHORITY,
        client_id=appconfig.CLIENT_ID,
        client_credential=appconfig.CLIENT_SECRET
    )


@bp_auth.before_request
def check_sso_enabled():
    if ssoauth is None and request.endpoint in (
        'auth.login_sso', 'auth.auth_response',
        'auth.student_register_sso', 'auth.instructor_register_sso'
    ):
        abort(404)


@bp_auth.route('/student/studentregister', methods=['GET', 'POST'])
def student_register():
    if current_user.is_authenticated:
        return redirect(url_for('main.student_index'))

    srform = StudentRegistrationForm()
    if srform.validate_on_submit():
        student = Student(username=srform.username.data,
                          firstname=srform.first_name.data,
                          lastname=srform.last_name.data,
                          wpi_id=srform.wpi_id.data,
                          email=srform.email.data,
                          phone=srform.phone.data,
                          gpa=srform.GPA.data,
                          graduation_date=srform.graduation_date.data,
                          )

        courses = [
            {
                "course_name": course_form.course.data.title,
                "grade": course_form.grade.data,
                "sa_experience": course_form.sa_experience.data,
            }
            for course_form in srform.courses
        ]

        student.set_password(srform.password.data)
        db.session.add(student)
        db.session.commit()
        for course in courses:
            course_obj = db.session.scalars(sqla.select(Course).where(Course.title == course['course_name'])).first()
            course_taken = CourseTaken(student_id=student.id, course_id=course_obj.id, grade=course['grade'])
            db.session.add(course_taken)
            if(course['sa_experience'] == True):
                student.taught.add(course_obj)
            db.session.commit()
        flash('Congratulations, you are now a registered student user!')
        return redirect(url_for('main.index'))
    return render_template('student_register.html', form=srform)


@bp_auth.route('/instructor/register', methods=['GET', 'POST'])
def instructor_register():
    if current_user.is_authenticated:
        return redirect(url_for('main.instructor_index'))

    irform = InstructorRegistrationForm()
    if irform.validate_on_submit():
        instructor = Instructor(username=irform.username.data,
                                firstname=irform.first_name.data,
                                lastname=irform.last_name.data,
                                wpi_id=irform.wpi_id.data,
                                email=irform.email.data,
                                phone=irform.phone.data,
                                )
        instructor.set_password(irform.password.data)
        db.session.add(instructor)
        db.session.commit()
        flash('Congratulations, you are now a registered instructor user!')
        return redirect(url_for('main.index'))

    return render_template('instructor_register.html', form=irform)


@bp_auth.route('/user/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.user_type == 'Student':
            return redirect(url_for('main.student_index'))
        else:
            return redirect(url_for('main.instructor_index'))

    lform = LoginForm()

    if request.method == 'POST':
        if lform.validate_on_submit():
            query = sqla.select(User).where(User.username == lform.username.data)
            user = db.session.scalars(query).first()

            if (user is None) or(user.get_password(lform.password.data) == False):
                flash('Invalid username or password!')
                return redirect(url_for('auth.login'))
            session.pop('sso_login', None)
            login_user(user, remember=lform.remember_me.data)
            if current_user.user_type=='Student':
                return redirect(url_for('main.student_index'))
            else:
                return redirect(url_for('main.instructor_index'))

    return render_template('login.html', form = lform)


@bp_auth.route(appconfig.REDIRECT_PATH)
def auth_response():
    result = ssoauth.complete_log_in(request.args)
    if "error" in result:
        return render_template("sso_error.html", result=result)
    session['sso_login'] = True
    # useful while registering initially, when collected other info and user type
    session['name'] = ssoauth.get_user()['name']
    session['email'] = ssoauth.get_user()['preferred_username']
    username = ssoauth.get_user()['preferred_username'].split('@')[0]
    checkuser = db.session.scalars(sqla.select(User).where(User.username == username)).first()
    if checkuser is None: # create page to gather data and user type, register in db
        return render_template("sso_choose_user.html", name=ssoauth.get_user()['name'])
    else:
        login_user(checkuser, remember=False)
        return redirect(url_for('auth.login'))


@bp_auth.route('/user/login/sso')
def login_sso():
    return render_template(
        'login_sso.html',
        **ssoauth.log_in(
            scopes=appconfig.SCOPE,  # Have user consent to scopes during log-in
            # Optional. If present, this absolute URL must match your app's redirect_uri registered in Microsoft Entra admin center
            redirect_uri=url_for("auth.auth_response", _external=True),
            prompt="select_account",  # Optional.
        )
    )


@bp_auth.route('/user/instructor/register/sso', methods=["GET", "POST"])
@session_required(session)
def instructor_register_sso():
    if current_user.is_authenticated:
        return redirect(url_for('main.instructor_index'))

    irform = SSO_InstructorRegistrationForm()
    if request.method == "POST":
        if irform.validate_on_submit():
            lname, fname = session['name'].split(',')
            instructor = Instructor(username = session['email'].split('@')[0],
                                    firstname=fname.strip(),
                                    lastname=lname.strip(),
                                    wpi_id=irform.wpi_id.data,
                                    email=session['email'],
                                    phone=irform.phone.data,
                                    )
            db.session.add(instructor)
            db.session.commit()
            user = db.session.scalars(sqla.select(User).where(User.username == session['email'].split('@')[0])).first()
            login_user(user, remember=False)
            flash('Congratulations, you are now a registered instructor and logged in with WPI SSO!')
            return redirect(url_for('main.instructor_index'))

    return render_template("instructor_register_sso.html", form=irform, name=session['name'])


@bp_auth.route('/user/student/register/sso', methods=["GET", "POST"])
@session_required(session)
def student_register_sso():
    if current_user.is_authenticated:
        return redirect(url_for('main.student_index'))

    srform = SSO_StudentRegistrationForm()
    if request.method == "POST":
        if srform.validate_on_submit():
            lname, fname = session['name'].split(',')
            student = Student(username=session['email'].split('@')[0],
                              firstname=fname.strip(),
                              lastname=lname.strip(),
                              wpi_id=srform.wpi_id.data,
                              email=session['email'],
                              phone=srform.phone.data,
                              gpa=srform.GPA.data,
                              graduation_date=srform.graduation_date.data,
                              )
            courses = [
                {
                    "course_name": course_form.course.data.title,
                    "grade": course_form.grade.data,
                    "sa_experience": course_form.sa_experience.data,
                }
                for course_form in srform.courses
            ]

            db.session.add(student)
            db.session.commit()

            for course in courses:
                course_obj = db.session.scalars(
                    sqla.select(Course).where(Course.title == course['course_name'])).first()
                course_taken = CourseTaken(student_id=student.id, course_id=course_obj.id, grade=course['grade'])
                db.session.add(course_taken)
                db.session.commit()
                if (course['sa_experience'] == True):
                    student.taught.add(course_obj)

            user = db.session.scalars(sqla.select(User).where(User.username == session['email'].split('@')[0])).first()
            login_user(user, remember=False)
            flash('Congratulations, you are now a registered student and logged in with WPI SSO!!')
            return redirect(url_for('main.student_index'))

    return render_template("student_register_sso.html", form=srform, name=session['name'])


@bp_auth.route('/user/logout', methods=['GET'])
@login_required
def logout():
    if ssoauth is not None and session.get('sso_login'):
        ssoauth.log_out(url_for("main.index", _external=True))
    session.clear()
    logout_user()
    return redirect(url_for('auth.login'))
