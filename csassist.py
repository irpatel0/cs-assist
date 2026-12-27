from config import Config

from app import create_app, db
from app.seed import seed_demo
import sqlalchemy as sqla
import sqlalchemy.orm as sqlo
from app.main.models import User, Student, Instructor, Course, Application, Position, CourseSection, CourseTaken
from werkzeug.middleware.proxy_fix import ProxyFix
import identity.web


app = create_app(Config)

app.jinja_env.globals.update(Auth=identity.web.Auth)  # Useful in template for B2C
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

@app.shell_context_processor
def make_shell_context():
    return {'sqla': sqla, 'sqlo': sqlo, 'db': db, 'User': User, 'Student': Student, 'Instructor': Instructor,
            'Course': Course, 'Application': Application, 'Position': Position, 'CourseSection': CourseSection, 'CourseTaken': CourseTaken}


with app.app_context():
    db.create_all()
    if not Config.DATABASE_URL:
        seed_demo()


if __name__ == "__main__":
    app.run()
