from app.db import Base, engine
from app.models.user import User
from app.models.quiz import Quiz, Question, Answer, QuizSubmission

Base.metadata.create_all(bind=engine)
