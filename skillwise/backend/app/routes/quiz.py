from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List

from app.db import SessionLocal
from app.models.quiz import Quiz, Question, Answer, QuizSubmission
from app.models.user import User
from app.services.auth import decode_access_token
from app.routes.auth import oauth2_scheme
from fastapi import HTTPException, status

router = APIRouter()

# --- Dependencies ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    user_id = decode_access_token(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# --- DTOs ---
class QuizCreate(BaseModel):
    title: str
    topic: str
    total_marks: int

class QuestionCreate(BaseModel):
    text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str

class AnswerSubmit(BaseModel):
    question_id: int
    selected_option: str

class QuizSubmit(BaseModel):
    answers: List[AnswerSubmit]

# --- ROUTES ---

# ✅ Now protected with login
@router.post("/quizzes/")
def create_quiz(
    quiz: QuizCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    print("✅ Received quiz creation payload:", quiz)
    new_quiz = Quiz(**quiz.dict())
    db.add(new_quiz)
    db.commit()
    db.refresh(new_quiz)
    return {"quiz_id": new_quiz.id}


@router.post("/quizzes/{quiz_id}/questions")
def add_questions(quiz_id: int, questions: List[QuestionCreate], db: Session = Depends(get_db)):
    for q in questions:
        question = Question(**q.dict(), quiz_id=quiz_id)
        db.add(question)
    db.commit()
    return {"message": f"{len(questions)} questions added"}


@router.post("/quizzes/{quiz_id}/submit")
def submit_quiz(
    quiz_id: int,
    submission: QuizSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    print(f"📥 Received {len(submission.answers)} answers for quiz {quiz_id}")

    score = 0
    submission_record = QuizSubmission(user_id=current_user.id, quiz_id=quiz_id, score=0)
    db.add(submission_record)
    db.commit()
    db.refresh(submission_record)

    for ans in submission.answers:
        question = db.query(Question).filter_by(id=ans.question_id).first()
        if not question:
            continue
        is_correct = (ans.selected_option.upper() == question.correct_option)
        if is_correct:
            score += 1
        db.add(Answer(
            submission_id=submission_record.id,
            question_id=ans.question_id,
            selected_option=ans.selected_option,
            is_correct=is_correct
        ))

    submission_record.score = score
    db.commit()

    return {"score": score, "submission_id": submission_record.id}


@router.get("/users/me/submissions")
def get_user_submissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    submissions = db.query(QuizSubmission).filter_by(user_id=current_user.id).all()
    return [{"quiz_id": s.quiz_id, "score": s.score, "submitted": str(s.submission_time)} for s in submissions]


@router.get("/quizzes/")
def list_quizzes(db: Session = Depends(get_db)):
    quizzes = db.query(Quiz).all()
    return [
        {
            "id": quiz.id,
            "title": quiz.title,
            "topic": quiz.topic,
            "total_marks": quiz.total_marks
        } for quiz in quizzes
    ]


@router.get("/quizzes/{quiz_id}")
def get_quiz_with_questions(quiz_id: int, db: Session = Depends(get_db)):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    return {
        "id": quiz.id,
        "title": quiz.title,
        "topic": quiz.topic,
        "total_marks": quiz.total_marks,
        "questions": [
            {
                "id": q.id,
                "text": q.text,
                "option_a": q.option_a,
                "option_b": q.option_b,
                "option_c": q.option_c,
                "option_d": q.option_d
            }
            for q in quiz.questions
        ]
    }


@router.get("/quizzes/{quiz_id}/leaderboard")
def get_leaderboard(quiz_id: int, db: Session = Depends(get_db)):
    from sqlalchemy import desc
    submissions = (
        db.query(QuizSubmission)
        .filter(QuizSubmission.quiz_id == quiz_id)
        .order_by(desc(QuizSubmission.score))
        .limit(5)
        .all()
    )

    leaderboard = [
        {
            "user": {
                "id": s.user.id,
                "name": s.user.name,
                "email": s.user.email,
            },
            "score": s.score,
            "submission_time": str(s.submission_time)
        }
        for s in submissions
    ]
    return leaderboard

@router.delete("/quizzes/{quiz_id}", response_model=dict)
def delete_quiz(
    quiz_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to delete quizzes")

    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    db.delete(quiz)
    db.commit()
    return {"message": f"Quiz {quiz_id} deleted successfully."}
