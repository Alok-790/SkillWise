from sqlalchemy import Column, DateTime, Integer, String, ForeignKey, Text, Boolean, CHAR, func
from sqlalchemy.orm import relationship
from app.db import Base
from pydantic import BaseModel

class QuizCreate(BaseModel):
    title: str
    topic: str
    total_marks: int

class Quiz(Base):
    __tablename__ = "quizzes"
    id = Column(Integer, primary_key=True)
    title = Column(String(100))
    topic = Column(String(100))
    total_marks = Column(Integer)

    questions = relationship("Question", back_populates="quiz")


class Question(Base):
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"))
    text = Column(Text)
    option_a = Column(Text)
    option_b = Column(Text)
    option_c = Column(Text)
    option_d = Column(Text)
    correct_option = Column(CHAR(1))

    quiz = relationship("Quiz", back_populates="questions")


class Answer(Base):
    __tablename__ = "answers"
    id = Column(Integer, primary_key=True)
    submission_id = Column(Integer, ForeignKey("quiz_submissions.id"))
    question_id = Column(Integer, ForeignKey("questions.id"))
    selected_option = Column(CHAR(1))
    is_correct = Column(Boolean)


class QuizSubmission(Base):
    __tablename__ = "quiz_submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    quiz_id = Column(Integer, ForeignKey("quizzes.id"))
    score = Column(Integer)
    submission_time = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="submissions")
    quiz = relationship("Quiz", backref="submissions")

