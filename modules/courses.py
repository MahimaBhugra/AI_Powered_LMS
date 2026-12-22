
from datetime import datetime, timezone

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from database.mongodb import get_collection


# MongoDB collections
courses_collection = get_collection("courses")
enrollments_collection = get_collection("enrollments")


# Create indexes
courses_collection.create_index("instructor_id")
enrollments_collection.create_index(
    [("student_id", 1), ("course_id", 1)],
    unique=True
)


# 1. Create a course
def create_course(title, description, category, instructor_id):

    title = title.strip()
    description = description.strip()
    category = category.strip()

    if not title or not description or not category:
        return False, "Please fill in all course fields."

    course = {
        "title": title,
        "description": description,
        "category": category,
        "instructor_id": instructor_id,
        "created_at": datetime.now(timezone.utc)
    }

    try:
        courses_collection.insert_one(course)
        return True, "Course created successfully!"

    except Exception as error:
        return False, f"Could not create course: {error}"


# 2. Get courses created by an instructor
def get_instructor_courses(instructor_id):

    return list(
        courses_collection.find({
            "instructor_id": instructor_id
        }).sort("created_at", -1)
    )


# 3. Get all available courses
def get_all_courses():

    return list(
        courses_collection.find().sort("created_at", -1)
    )


# 4. Update a course
def update_course(
    course_id,
    instructor_id,
    title,
    description,
    category
):

    if not title.strip() or not description.strip() or not category.strip():
        return False, "All fields are required."

    try:
        result = courses_collection.update_one(
            {
                "_id": ObjectId(course_id),
                "instructor_id": instructor_id
            },
            {
                "$set": {
                    "title": title.strip(),
                    "description": description.strip(),
                    "category": category.strip(),
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )

        if result.matched_count == 0:
            return False, "Course not found or you do not own this course."

        return True, "Course updated successfully!"

    except Exception as error:
        return False, f"Could not update course: {error}"


# 5. Delete a course
def delete_course(course_id, instructor_id):

    try:
        result = courses_collection.delete_one({
            "_id": ObjectId(course_id),
            "instructor_id": instructor_id
        })

        if result.deleted_count == 0:
            return False, "Course not found or you do not own this course."

        # Remove associated student enrollments
        enrollments_collection.delete_many({
            "course_id": course_id
        })

        return True, "Course deleted successfully!"

    except Exception as error:
        return False, f"Could not delete course: {error}"


# 6. Enroll a student in a course
def enroll_student(student_id, course_id):

    try:
        course = courses_collection.find_one({
            "_id": ObjectId(course_id)
        })

        if not course:
            return False, "Course does not exist."

        enrollment = {
            "student_id": student_id,
            "course_id": course_id,
            "enrolled_at": datetime.now(timezone.utc)
        }

        enrollments_collection.insert_one(enrollment)

        return True, "Successfully enrolled in the course!"

    except DuplicateKeyError:
        return False, "You are already enrolled in this course."

    except Exception as error:
        return False, f"Enrollment failed: {error}"


# 7. Get courses enrolled by a student
def get_student_courses(student_id):

    enrollments = list(
        enrollments_collection.find({
            "student_id": student_id
        }).sort("enrolled_at", -1)
    )

    enrolled_courses = []

    for enrollment in enrollments:

        course = courses_collection.find_one({
            "_id": ObjectId(enrollment["course_id"])
        })

        if course:
            enrolled_courses.append(course)

    return enrolled_courses
