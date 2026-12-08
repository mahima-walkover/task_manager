from app import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(50), nullable=False)
    profile_pic= db.Column(db.String(150), nullable=False)
    about_yourself = db.Column(db.String(150), nullable=False)
    video = db.Column(db.String(150), nullable=False)
    audio = db.Column(db.String(150), nullable=False)
