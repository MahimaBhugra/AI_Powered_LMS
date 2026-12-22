
from modules.courses import get_instructor_courses
from modules.quiz_generator import generate_quiz_from_material

# Enter the email of your instructor account.
instructor_email = input("Enter instructor email: ")

from database.mongodb import get_collection

users_collection = get_collection("users")

instructor = users_collection.find_one({
    "email": instructor_email.strip().lower(),
    "role": "instructor"
})

if not instructor:
    print("Instructor account not found.")
    raise SystemExit

instructor_id = str(instructor["_id"])

courses = get_instructor_courses(instructor_id)

if not courses:
    print("No courses found.")
    raise SystemExit

print("\nAvailable courses:")

for index, course in enumerate(courses, start=1):
    print(f"{index}. {course['title']}")

choice = int(input("\nSelect course number: "))

if choice < 1 or choice > len(courses):
    print("Invalid course selection.")
    raise SystemExit

selected_course = courses[choice - 1]

success, message, quiz_id = generate_quiz_from_material(
    course_id=str(selected_course["_id"]),
    instructor_id=instructor_id,
    number_of_questions=5
)

print("\nResult:", message)

if success:
    print("Generated Quiz ID:", quiz_id)
