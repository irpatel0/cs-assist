import sqlalchemy as sqla
from flask_wtf import FlaskForm
from wtforms import (
    FloatField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Regexp
from wtforms_sqlalchemy.fields import QuerySelectField

from app import db
from app.main.models import Course


class CourseForm(FlaskForm):
    course_number = QuerySelectField('Course Number',
                query_factory = lambda: db.session.scalars(sqla.select(Course).order_by(sqla.text('Course.number'))),
                get_label = lambda theCourse : f"{theCourse.number} - {theCourse.title}"
    )
    section = StringField('Section', validators=[Length(min=1, max=5)])
    year = StringField(
        'Year the course is being taught',
        validators=[Length(min=1, max=4), Regexp(r'^\d{4}$', message='Please enter a valid 4-digit year')],
    )
    term = SelectField(
        'Term the course is being taught',
        choices=[
            ('A', 'A-Term'),
            ('B', 'B-Term'),
            ('C', 'C-Term'),
            ('D', 'D-Term'),
            ('F', 'Fall Semester'),
            ('S', 'Spring Semester'),
        ],
        validators=[DataRequired()],
    )
    submit = SubmitField('Post')


class PositionForm(FlaskForm):
    num_SAs = IntegerField('Number of SAs', validators=[DataRequired(), NumberRange(min=0)])
    min_GPA = FloatField('Min GPA', validators=[DataRequired(), NumberRange(0, 4)])
    min_grade = SelectField(
        'Min Grade',
        choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('F', 'F'), ('NR', 'NR')],
        validators=[DataRequired()],
    )
    submit = SubmitField('Post')


class UpdateCourseForm(FlaskForm):
    course_number = QuerySelectField('Course Number',
                query_factory = lambda: db.session.scalars(sqla.select(Course).order_by(sqla.text('Course.number'))),
                get_label = lambda theCourse : f"{theCourse.number} - {theCourse.title}"
    )
    section = StringField('Section', validators=[Length(min=1, max=5)])
    year_taken = StringField(
        'Year the course is being taught',
        validators=[Length(min=1, max=4), Regexp(r'^\d{4}$', message='Please enter a valid 4-digit year')],
    )
    term_taken = SelectField('Term the course is being taught',
                             choices=[('A', 'A-Term'), ('B', 'B-Term'), ('C', 'C-Term'), ('D', 'D-Term'),
                                      ('F', 'Fall Semester'), ('S', 'Spring Semester')], validators=[DataRequired()])
    submit = SubmitField('Update')
