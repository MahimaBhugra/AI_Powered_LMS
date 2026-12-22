
import random
import uuid
from datetime import datetime, timedelta, timezone

from bson import ObjectId

from database.mongodb import get_collection


quizzes_collection = get_collection("quizzes")
courses_collection = get_collection("courses")
enrollments_collection = get_collection("enrollments")
attempts_collection = get_collection("quiz_attempts")

attempts_collection.create_index(
    [("student_id", 1), ("quiz_id", 1)]
)


def start_quiz(student_id, quiz_id, duration_minutes=15):
    """
    Creates a randomized quiz attempt.
    Returns student-safe questions without correct answers.
    """

    try:
        if not 1 <= duration_minutes <= 180:
            return False, "Invalid quiz duration.", None

        quiz = quizzes_collection.find_one({
            "_id": ObjectId(quiz_id),
            "status": "published"
        })

        if not quiz:
            return False, "Quiz not found or not published.", None

        course_id = str(quiz["course_id"])

        # Confirm that the student is enrolled in this course.
        enrollment = enrollments_collection.find_one({
            "student_id": student_id,
            "course_id": course_id
        })

        if not enrollment:
            return False, "You are not enrolled in this course.", None

        questions = quiz.get("questions", [])

        if not questions:
            return False, "This quiz has no questions.", None

        randomized_questions = []
        answer_key = {}

        question_list = list(questions)
        random.shuffle(question_list)

        for question in question_list:
            question_id = str(uuid.uuid4())

            original_options = question.get("options", [])
            correct_index = question.get("correct_answer")

            if (
                not isinstance(correct_index, int)
                or isinstance(correct_index, bool)
                or correct_index < 0
                or correct_index >= len(original_options)
            ):
                return False, "The quiz contains an invalid answer key.", None

            options = []
            for option in original_options:
                options.append({
                    "option_id": str(uuid.uuid4()),
                    "text": option
                })

            correct_option_id = options[correct_index]["option_id"]
            random.shuffle(options)

            answer_key[question_id] = correct_option_id

            randomized_questions.append({
                "question_id": question_id,
                "question": question.get("question", ""),
                "options": options
            })

        started_at = datetime.now(timezone.utc)
        deadline = started_at + timedelta(minutes=duration_minutes)

        attempt = {
            "student_id": student_id,
            "quiz_id": str(quiz["_id"]),
            "course_id": course_id,
            "quiz_title": quiz.get("title", "Quiz"),
            "questions": randomized_questions,
            "answer_key": answer_key,
            "answers": {},
            "started_at": started_at,
            "deadline": deadline,
            "status": "in_progress",
            "score": None,
            "total_questions": len(randomized_questions)
        }

        result = attempts_collection.insert_one(attempt)

        student_questions = [
            {
                "question_id": question["question_id"],
                "question": question["question"],
                "options": question["options"]
            }
            for question in randomized_questions
        ]

        safe_attempt = {
    "attempt_id": str(result.inserted_id),
    "quiz_id": str(quiz["_id"]),
    "quiz_title": attempt["quiz_title"],
    "questions": student_questions,
    "started_at": started_at,
    "deadline": deadline,
    "duration_minutes": duration_minutes
}

        return True, "Quiz started successfully!", safe_attempt

    except Exception as error:
        return False, f"Could not start quiz: {error}", None


def submit_quiz(student_id, attempt_id, submitted_answers):
    """
    Grades answers on the server and saves the result.
    submitted_answers format:
    {
        "question_id": "selected_option_id"
    }
    """

    try:
        attempt = attempts_collection.find_one({
            "_id": ObjectId(attempt_id),
            "student_id": student_id
        })

        if not attempt:
            return False, "Quiz attempt not found.", None

        if attempt["status"] != "in_progress":
            return False, "This quiz attempt has already been submitted or expired.", None

        now = datetime.now(timezone.utc)
        deadline = attempt["deadline"]
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=timezone.utc)

        if now > deadline:
            attempts_collection.update_one(
                {"_id": attempt["_id"]},
                {"$set": {
                    "status": "expired",
                    "submitted_at": now
                }}
            )
            return False, "The quiz time has expired.", None

        if not isinstance(submitted_answers, dict):
            return False, "Invalid answer submission.", None

        answer_key = attempt["answer_key"]
        valid_question_ids = set(answer_key.keys())

        # Reject answers for questions that do not belong to this attempt.
        if not set(submitted_answers.keys()).issubset(valid_question_ids):
            return False, "Invalid question submitted.", None

        # Check that every selected option belongs to its question.
        option_lookup = {
            question["question_id"]: {
                option["option_id"]
                for option in question["options"]
            }
            for question in attempt["questions"]
        }

        for question_id, selected_option in submitted_answers.items():
            if selected_option not in option_lookup[question_id]:
                return False, "Invalid option submitted.", None

        score = 0

        for question_id, correct_option_id in answer_key.items():
            selected_option = submitted_answers.get(question_id)

            if selected_option == correct_option_id:
                score += 1

        total_questions = len(answer_key)

        update_result = attempts_collection.update_one(
            {
                "_id": attempt["_id"],
                "student_id": student_id,
                "status": "in_progress"
            },
            {
                "$set": {
                    "answers": submitted_answers,
                    "score": score,
                    "total_questions": total_questions,
                    "submitted_at": now,
                    "status": "submitted"
                }
            }
        )

        if update_result.modified_count == 0:
            return False, "This attempt could not be submitted.", None

        result_data = {
            "score": score,
            "total_questions": total_questions,
            "percentage": round(
                (score / total_questions) * 100, 2
            ) if total_questions else 0
        }

        return True, "Quiz submitted successfully!", result_data

    except Exception as error:
        return False, f"Could not submit quiz: {error}", None


def get_student_attempts(student_id):
    return list(
        attempts_collection.find(
            {
                "student_id": student_id,
                "status": {"$in": ["submitted", "expired"]}
            },
            {
                "answer_key": 0
            }
        ).sort("submitted_at", -1)
    )
