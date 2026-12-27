from flask_wtf import FlaskForm
from wtforms import (
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import DataRequired, Length, Regexp


class ApplyForm(FlaskForm):
    grade = SelectField(
        'Grade earned in the course',
        choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('F', 'F'), ('NR', 'NR')],
        validators=[DataRequired()],
    )
    year_taken = StringField(
        'Year you took the course',
        validators=[Length(min=1, max=4), Regexp(r'^\d{4}$', message='Please enter a valid 4-digit year')],
    )
    term_taken = SelectField(
        'Term you took the course',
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
    submit = SubmitField('Apply')
