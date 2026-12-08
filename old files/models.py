from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(225) , nullable=False)
    profile_pic = db.Column(db.String(255), nullable=True)

'''tasks = db.relationship(
        "Task",
        backref="owner",
        lazy=True
    )


class Task(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(100), nullable=False)

    status = db.Column(
        db.String(20),
        default="pending"
    )
    attachments = db.Column(db.String(255), nullable=False)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    def to_dict(self):

        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "user_id": self.user_id
    '''
