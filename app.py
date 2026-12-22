import os
from datetime import datetime, timezone
import streamlit as st

from modules.authentication import (
    register_user,
    login_user
)

from modules.courses import (
    create_course,
    get_instructor_courses,
    get_all_courses,
    update_course,
    delete_course,
    enroll_student,
    get_student_courses
)

from modules.materials import (
    upload_course_material,
    get_course_materials
)

from modules.quiz_generator import (
    generate_quiz_from_material,
    get_instructor_quizzes,
    update_quiz,
    publish_quiz,
    delete_quiz,
    get_published_quizzes
)

from modules.assessment import (
    start_quiz,
    submit_quiz,
    get_student_attempts
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AI-Powered LMS",
    page_icon="🎓",
    layout="wide"
)


# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None


# ==================================================
# ACTIVE QUIZ DISPLAY AND COUNTDOWN TIMER
# ==================================================

@st.fragment(run_every="1s")
def render_active_quiz(active_attempt, student_id):
    """Display an active quiz and refresh its countdown every second."""
    deadline = active_attempt["deadline"]
    if deadline.tzinfo is None:
        deadline = deadline.replace(tzinfo=timezone.utc)

    remaining_seconds = max(0, int((deadline - datetime.now(timezone.utc)).total_seconds()))
    minutes, seconds = divmod(remaining_seconds, 60)

    st.subheader(active_attempt.get("quiz_title", "Quiz"))
    st.markdown(f"### Time remaining: **{minutes:02d}:{seconds:02d}**")

    if remaining_seconds <= 120 and remaining_seconds > 0:
        st.warning("Your quiz time is almost over. Please submit your answers.")

    submitted_answers = {}
    for index, question in enumerate(active_attempt["questions"], start=1):
        st.markdown(f"**Q{index}. {question['question']}**")
        option_lookup = {
            option["option_id"]: option["text"]
            for option in question["options"]
        }
        selected_option = st.radio(
            "Choose your answer:",
            options=list(option_lookup.keys()),
            format_func=lambda option_id, lookup=option_lookup: lookup[option_id],
            index=None,
            key=f"response_{active_attempt['attempt_id']}_{question['question_id']}"
        )
        submitted_answers[question["question_id"]] = selected_option
        st.divider()

    if remaining_seconds == 0:
        st.error("Time is up. Your quiz is being submitted.")
        answers = {qid: option for qid, option in submitted_answers.items() if option is not None}
        success, message, result = submit_quiz(
            student_id, active_attempt["attempt_id"], answers
        )
        st.session_state.active_quiz_attempt = None
        if success:
            st.session_state.last_quiz_result = result
            st.session_state.last_quiz_message = message
        else:
            st.session_state.last_quiz_message = message
        st.rerun()

    if st.button("Submit Quiz", type="primary", key=f"submit_{active_attempt['attempt_id']}"):
        answers = {qid: option for qid, option in submitted_answers.items() if option is not None}
        with st.spinner("Evaluating your answers..."):
            success, message, result = submit_quiz(
                student_id, active_attempt["attempt_id"], answers
            )
        if success:
            st.session_state.active_quiz_attempt = None
            st.session_state.last_quiz_result = result
            st.session_state.last_quiz_message = message
            st.rerun()
        else:
            st.error(message)


# ==================================================
# APPLICATION HEADER
# ==================================================

st.title("🎓 AI-Powered LMS & Assessment Platform")
st.caption("A learning platform with AI-powered assessments")


# ==================================================
# LOGGED-IN USER SECTION
# ==================================================

if st.session_state.logged_in:

    user = st.session_state.user

    # --------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------

    st.sidebar.title("User Panel")
    st.sidebar.write(f"Welcome, **{user['name']}**")
    st.sidebar.write(f"Role: {user['role'].title()}")

    if st.sidebar.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.user = None

        st.rerun()


    # ==================================================
    # INSTRUCTOR DASHBOARD
    # ==================================================

    if user["role"] == "instructor":

        st.header("Instructor Dashboard")

        create_tab, manage_tab, materials_tab, quiz_tab = st.tabs([
            "Create Course",
            "Manage Courses",
            "Upload Materials",
            "Manage Quizzes"
        ])


        # ==================================================
        # CREATE COURSE
        # ==================================================

        with create_tab:

            st.subheader("Create a New Course")

            with st.form("create_course_form"):

                course_title = st.text_input(
                    "Course Title",
                    placeholder="Enter course title"
                )

                course_description = st.text_area(
                    "Course Description",
                    placeholder="Describe your course"
                )

                course_category = st.text_input(
                    "Course Category",
                    placeholder="Example: Python, Mathematics, Science"
                )

                create_button = st.form_submit_button(
                    "Create Course"
                )

                if create_button:

                    success, message = create_course(
                        course_title,
                        course_description,
                        course_category,
                        user["id"]
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)


        # ==================================================
        # MANAGE COURSES
        # ==================================================

        with manage_tab:

            st.subheader("Manage Your Courses")

            courses = get_instructor_courses(user["id"])

            if not courses:

                st.info("You have not created any courses yet.")

            else:

                for course in courses:

                    course_id = str(course["_id"])

                    with st.container(border=True):

                        st.subheader(course["title"])

                        st.write(course["description"])

                        st.caption(
                            f"Category: {course['category']}"
                        )

                        with st.expander("Edit Course"):

                            with st.form(
                                f"edit_course_{course_id}"
                            ):

                                updated_title = st.text_input(
                                    "Course Title",
                                    value=course["title"]
                                )

                                updated_description = st.text_area(
                                    "Course Description",
                                    value=course["description"]
                                )

                                updated_category = st.text_input(
                                    "Course Category",
                                    value=course["category"]
                                )

                                update_button = st.form_submit_button(
                                    "Update Course"
                                )

                                if update_button:

                                    success, message = update_course(
                                        course_id,
                                        user["id"],
                                        updated_title,
                                        updated_description,
                                        updated_category
                                    )

                                    if success:
                                        st.success(message)
                                        st.rerun()
                                    else:
                                        st.error(message)

                        if st.button(
                            "Delete Course",
                            key=f"delete_course_{course_id}"
                        ):

                            success, message = delete_course(
                                course_id,
                                user["id"]
                            )

                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)


        # ==================================================
        # UPLOAD COURSE MATERIALS
        # ==================================================

        with materials_tab:

            st.subheader("Upload Course Materials")

            courses = get_instructor_courses(user["id"])

            if not courses:

                st.info(
                    "Create a course before uploading materials."
                )

            else:

                course_options = {
                    str(course["_id"]): course["title"]
                    for course in courses
                }

                selected_course_id = st.selectbox(
                    "Select Course",
                    list(course_options.keys()),
                    format_func=lambda course_id: course_options[course_id],
                    key="material_course"
                )

                uploaded_file = st.file_uploader(
                    "Upload Study Material",
                    type=["pdf", "docx"],
                    help="Maximum file size: 10 MB"
                )

                if uploaded_file is not None:

                    st.write(
                        "Selected file:",
                        uploaded_file.name
                    )

                    if st.button("Upload Material"):

                        with st.spinner(
                            "Processing document. Please wait..."
                        ):

                            success, message = upload_course_material(
                                uploaded_file,
                                selected_course_id,
                                user["id"]
                            )

                            if success:
                                st.success(message)
                            else:
                                st.error(message)

                st.divider()

                st.subheader("Uploaded Materials")

                materials = get_course_materials(
                    selected_course_id
                )

                if not materials:

                    st.info(
                        "No materials uploaded for this course."
                    )

                else:

                    for material in materials:

                        st.write(
                            f"📄 {material['filename']}"
                        )

                        st.caption(
                            f"Text chunks stored: {material['chunk_count']}"
                        )


        # ==================================================
        # MANAGE QUIZZES
        # ==================================================

        with quiz_tab:

            st.subheader("AI Quiz Generation")

            courses = get_instructor_courses(user["id"])

            if not courses:

                st.info(
                    "Create a course before generating quizzes."
                )

            else:

                course_options = {
                    str(course["_id"]): course["title"]
                    for course in courses
                }

                selected_course_id = st.selectbox(
                    "Select Course for Quiz",
                    list(course_options.keys()),
                    format_func=lambda course_id: course_options[course_id],
                    key="quiz_course"
                )

                materials = get_course_materials(
                    selected_course_id
                )

                if not materials:

                    st.warning(
                        "Upload course material before generating a quiz."
                    )

                else:

                    material_options = {
                        material["material_id"]: material["filename"]
                        for material in materials
                    }

                    selected_material_id = st.selectbox(
                        "Select Study Material",
                        list(material_options.keys()),
                        format_func=lambda material_id: (
                            material_options[material_id]
                        ),
                        key="quiz_material"
                    )

                    question_count = st.number_input(
                        "Number of Questions",
                        min_value=1,
                        max_value=15,
                        value=5,
                        step=1
                    )

                    if st.button(
                        "Generate AI Quiz",
                        type="primary"
                    ):

                        with st.spinner(
                            "Generating questions using Groq..."
                        ):

                            success, message, quiz_id = (
                                generate_quiz_from_material(
                                    course_id=selected_course_id,
                                    instructor_id=user["id"],
                                    number_of_questions=int(question_count),
                                    material_id=selected_material_id
                                )
                            )

                            if success:

                                st.success(message)
                                st.rerun()

                            else:

                                st.error(message)

            st.divider()

            st.subheader("Your Generated Quizzes")

            quizzes = get_instructor_quizzes(user["id"])

            if not quizzes:

                st.info("No quizzes generated yet.")

            else:

                for quiz in quizzes:

                    quiz_id = str(quiz["_id"])

                    with st.expander(
                        f"{quiz['title']} — {quiz['status'].title()}"
                    ):

                        st.write(
                            f"**Number of Questions:** "
                            f"{len(quiz['questions'])}"
                        )

                        st.write(
                            f"**Status:** {quiz['status'].title()}"
                        )

                        # ----------------------------------
                        # EDIT DRAFT QUIZ
                        # ----------------------------------

                        if quiz["status"] == "draft":

                            edited_questions = []

                            with st.form(
                                f"edit_quiz_{quiz_id}"
                            ):

                                edited_title = st.text_input(
                                    "Quiz Title",
                                    value=quiz["title"]
                                )

                                for index, question in enumerate(
                                    quiz["questions"]
                                ):

                                    st.markdown(
                                        f"### Question {index + 1}"
                                    )

                                    edited_question = st.text_area(
                                        "Question",
                                        value=question["question"],
                                        key=(
                                            f"question_{quiz_id}_{index}"
                                        )
                                    )

                                    edited_options = []

                                    for option_index, option in enumerate(
                                        question["options"]
                                    ):

                                        edited_option = st.text_input(
                                            f"Option {option_index + 1}",
                                            value=option,
                                            key=(
                                                f"option_{quiz_id}_"
                                                f"{index}_{option_index}"
                                            )
                                        )

                                        edited_options.append(
                                            edited_option
                                        )

                                    correct_answer = st.selectbox(
                                        "Correct Answer",
                                        options=[0, 1, 2, 3],
                                        index=question["correct_answer"],
                                        format_func=lambda answer: (
                                            f"Option {chr(65 + answer)}"
                                        ),
                                        key=(
                                            f"answer_{quiz_id}_{index}"
                                        )
                                    )

                                    explanation = st.text_area(
                                        "Explanation",
                                        value=question["explanation"],
                                        key=(
                                            f"explanation_{quiz_id}_{index}"
                                        )
                                    )

                                    source_excerpt = st.text_area(
                                        "Source Excerpt",
                                        value=question["source_excerpt"],
                                        key=(
                                            f"source_{quiz_id}_{index}"
                                        )
                                    )

                                    edited_questions.append({
                                        "question": edited_question,
                                        "options": edited_options,
                                        "correct_answer": correct_answer,
                                        "explanation": explanation,
                                        "source_excerpt": source_excerpt
                                    })

                                save_button = st.form_submit_button(
                                    "Save Changes"
                                )

                            if save_button:

                                success, message = update_quiz(
                                    quiz_id,
                                    user["id"],
                                    edited_title,
                                    edited_questions
                                )

                                if success:

                                    st.success(message)
                                    st.rerun()

                                else:

                                    st.error(message)


                            # ----------------------------------
                            # PUBLISH AND DELETE DRAFT
                            # ----------------------------------

                            col1, col2 = st.columns(2)

                            with col1:

                                if st.button(
                                    "Publish Quiz",
                                    key=f"publish_{quiz_id}"
                                ):

                                    success, message = publish_quiz(
                                        quiz_id,
                                        user["id"]
                                    )

                                    if success:

                                        st.success(message)
                                        st.rerun()

                                    else:

                                        st.error(message)

                            with col2:

                                if st.button(
                                    "Delete Draft",
                                    key=f"delete_quiz_{quiz_id}"
                                ):

                                    success, message = delete_quiz(
                                        quiz_id,
                                        user["id"]
                                    )

                                    if success:

                                        st.success(message)
                                        st.rerun()

                                    else:

                                        st.error(message)

                        else:

                            st.success(
                                "This quiz has been published."
                            )

                            st.info(
                                "Published quizzes are available for "
                                "student assessment in the next phase."
                            )


    # ==================================================
    # STUDENT DASHBOARD
    # ==================================================

    elif user["role"] == "student":

        st.header("Student Dashboard")

        browse_tab, enrolled_tab, quizzes_tab = st.tabs([
            "Browse Courses",
            "My Courses",
            "My Quizzes"
        ])


        # ==================================================
        # BROWSE COURSES
        # ==================================================

        with browse_tab:

            st.subheader("Available Courses")

            courses = get_all_courses()

            if not courses:

                st.info(
                    "No courses are currently available."
                )

            else:

                for course in courses:

                    course_id = str(course["_id"])

                    with st.container(border=True):

                        st.subheader(course["title"])

                        st.write(course["description"])

                        st.caption(
                            f"Category: {course['category']}"
                        )

                        if st.button(
                            "Enroll in Course",
                            key=f"enroll_{course_id}"
                        ):

                            success, message = enroll_student(
                                user["id"],
                                course_id
                            )

                            if success:
                                st.success(message)
                            else:
                                st.warning(message)


        # ==================================================
        # MY COURSES AND STUDY MATERIALS
        # ==================================================

        with enrolled_tab:

            st.subheader("My Enrolled Courses")

            my_courses = get_student_courses(user["id"])

            if not my_courses:

                st.info(
                    "You have not enrolled in any courses yet."
                )

            else:

                for course in my_courses:

                    course_id = str(course["_id"])

                    with st.container(border=True):

                        st.subheader(course["title"])

                        st.write(course["description"])

                        st.caption(
                            f"Category: {course['category']}"
                        )

                        st.divider()

                        st.markdown("**Course Materials**")

                        materials = get_course_materials(
                            course_id
                        )

                        if not materials:

                            st.info(
                                "No study materials uploaded yet."
                            )

                        else:

                            for material in materials:

                                st.write(
                                    f"📄 {material['filename']}"
                                )

                                file_path = material["file_path"]

                                if os.path.isfile(file_path):

                                    with open(
                                        file_path,
                                        "rb"
                                    ) as file:

                                        file_bytes = file.read()

                                    st.download_button(
                                        label="Download Material",
                                        data=file_bytes,
                                        file_name=material["filename"],
                                        key=(
                                            f"download_"
                                            f"{material['material_id']}"
                                        )
                                    )

                                else:

                                    st.error(
                                        "The material file could not be found."
                                    )


        # ==================================================
        # STUDENT QUIZZES
        # ==================================================

        with quizzes_tab:

            st.subheader("Available Quizzes")
            my_courses = get_student_courses(user["id"])

            if not my_courses:
                st.info("Enroll in a course to access its quizzes.")
            else:
                for course in my_courses:
                    course_id = str(course["_id"])
                    st.markdown(f"### {course['title']}")
                    quizzes = get_published_quizzes(course_id)

                    if not quizzes:
                        st.info("No published quizzes available yet.")
                        continue

                    for quiz in quizzes:
                        quiz_id = str(quiz["_id"])
                        with st.container(border=True):
                            st.write(f"**{quiz['title']}**")
                            st.caption(
                                f"Questions: {len(quiz.get('questions', []))}"
                            )

                            active_attempt = st.session_state.get(
                                "active_quiz_attempt"
                            )

                            if active_attempt is None:
                                if st.button(
                                    "Start Quiz",
                                    key=f"start_quiz_{quiz_id}",
                                    type="primary"
                                ):
                                    with st.spinner("Preparing your quiz..."):
                                        success, message, attempt_data = start_quiz(
                                            user["id"],
                                            quiz_id,
                                            duration_minutes=15
                                        )
                                    if success:
                                        st.session_state.active_quiz_attempt = attempt_data
                                        st.rerun()
                                    else:
                                        st.error(message)

                            elif active_attempt.get("quiz_id") == quiz_id:
                                render_active_quiz(active_attempt, user["id"])
                            else:
                                st.warning(
                                    "You already have an active quiz. "
                                    "Please complete it before starting another one."
                                )

            if st.session_state.get("last_quiz_result"):
                result = st.session_state.pop("last_quiz_result")
                message = st.session_state.pop(
                    "last_quiz_message", "Quiz submitted successfully!"
                )
                st.success(message)
                st.metric(
                    "Your Score",
                    f"{result['score']} / {result['total_questions']}"
                )
                st.metric("Percentage", f"{result['percentage']}%")
            elif st.session_state.get("last_quiz_message"):
                st.warning(st.session_state.pop("last_quiz_message"))

            st.divider()
            st.subheader("My Quiz Results")

            attempts = get_student_attempts(user["id"])

            if not attempts:
                st.info("You have not completed any quizzes yet.")
            else:
                for attempt in attempts:
                    with st.container(border=True):
                        st.write(
                            f"**{attempt.get('quiz_title', 'Quiz')}**"
                        )

                        if attempt["status"] == "submitted":
                            score = attempt.get("score", 0)
                            total = attempt.get("total_questions", 0)
                            percentage = (score / total * 100) if total else 0

                            st.write(f"Score: {score} / {total}")
                            st.progress(int(percentage))
                            st.caption(f"Percentage: {percentage:.2f}%")
                        else:
                            st.warning("This quiz attempt expired.")


# ==================================================
# LOGIN AND REGISTRATION
# ==================================================

else:

    login_tab, register_tab = st.tabs([
        "Login",
        "Register"
    ])


    # ==================================================
    # LOGIN
    # ==================================================

    with login_tab:

        st.subheader("Login to Your Account")

        with st.form("login_form"):

            login_email = st.text_input(
                "Email Address"
            )

            login_password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button(
                "Login"
            )

            if login_button:

                success, message, user_data = login_user(
                    login_email,
                    login_password
                )

                if success:

                    st.session_state.logged_in = True
                    st.session_state.user = user_data

                    st.success(message)

                    st.rerun()

                else:

                    st.error(message)


    # ==================================================
    # REGISTRATION
    # ==================================================

    with register_tab:

        st.subheader("Create a New Account")

        with st.form("register_form"):

            register_name = st.text_input(
                "Full Name"
            )

            register_email = st.text_input(
                "Email Address"
            )

            register_password = st.text_input(
                "Password",
                type="password"
            )

            register_role = st.selectbox(
                "Register As",
                ["student", "instructor"]
            )

            instructor_code = None

            if register_role == "instructor":

                instructor_code = st.text_input(
                    "Instructor Invitation Code",
                    type="password"
                )

            register_button = st.form_submit_button(
                "Register"
            )

            if register_button:

                success, message = register_user(
                    register_name,
                    register_email,
                    register_password,
                    register_role,
                    instructor_code
                )

                if success:

                    st.success(message)

                    st.info(
                        "You can now log in using your registered account."
                    )

                else:

                    st.error(message)


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "AI-Powered LMS & Assessment Platform | "
    "Python + Streamlit + MongoDB + ChromaDB + Groq"
)