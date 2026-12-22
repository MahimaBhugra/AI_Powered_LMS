# AI-Powered LMS & Assessment Platform

**An AI-powered Learning Management System built using Python, Streamlit, Groq API, MongoDB, and ChromaDB.**

## Project Overview

The AI-Powered LMS & Assessment Platform is designed to simplify the teaching and learning process by integrating Generative AI into an online learning environment.

Instructors can create courses, upload learning materials in PDF and DOCX formats, and automatically generate multiple-choice quizzes using AI. Generated quizzes can be reviewed, edited, and approved before being published for students.

Students can enroll in courses, attempt timed assessments, and track their quiz performance.

## Features

### 1. Instructor Panel
- Secure instructor registration and login.
- Create, update, and delete courses.
- Upload course materials in PDF and DOCX formats.
- Extract and process text from uploaded documents.
- Store document chunks in ChromaDB.
- Generate AI-powered quizzes from course materials.
- Review and edit AI-generated questions.
- Publish approved quizzes.
- Manage draft and published quizzes.

### 2. Student Panel
- Secure student registration and login.
- Browse available courses.
- Enroll in courses.
- Access published quizzes.
- Attempt timed assessments.
- Randomized questions and answer options.
- Automatic quiz submission when time expires.
- Server-side answer evaluation and score calculation.
- View previous quiz attempts and results.

### 3. AI-Powered Capabilities
- Automatic MCQ generation from uploaded learning materials.
- Context-based question generation using course content.
- Structured JSON output validation.
- Question explanations and source excerpts.
- Basic safeguards against prompt injection and irrelevant content.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Web application interface |
| Groq API | AI-powered quiz generation |
| MongoDB Atlas | Database management |
| ChromaDB | Course material storage and retrieval |
| PyMuPDF | PDF text extraction |
| python-docx | DOCX document processing |
| Pydantic | Data validation |
| bcrypt | Password hashing |
| python-dotenv | Environment variable management |

## Project Structure

```text
AI_Powered_LMS/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
│
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── database/
│   ├── __init__.py
│   ├── mongodb.py
│   └── chromadb.py
│
├── services/
│   ├── __init__.py
│   ├── groq_service.py
│   ├── document_processor.py
│   └── embedding_service.py
│
├── modules/
│   ├── __init__.py
│   ├── authentication.py
│   ├── courses.py
│   ├── materials.py
│   ├── quiz_generator.py
│   └── assessment.py
│
├── pages/
│   ├── instructor.py
│   └── student.py
│
├── uploads/
└── chroma_db/
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/MahimaBhugra/AI_Powered_LMS.git
cd AI_Powered_LMS
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory and add:

```env
GROQ_API_KEY=your_groq_api_key
MONGO_URI=your_mongodb_connection_string
DATABASE_NAME=ai_lms
CHROMA_PATH=./chroma_db
GROQ_MODEL=openai/gpt-oss-120b
INSTRUCTOR_INVITE_CODE=your_instructor_invite_code
```

Replace the placeholder values with your actual credentials.

**Note:** Never upload your `.env` file or expose API keys and database credentials publicly.

### 5. Run the Application

```bash
streamlit run app.py
```

Open the application in your browser:

```text
http://localhost:8501
```

## Application Workflow

1. Users register and log in as instructors or students.
2. Instructors create courses and upload learning materials.
3. The system extracts text from uploaded documents.
4. Extracted content is divided into smaller chunks and stored in ChromaDB.
5. Instructors generate quizzes using AI based on the uploaded materials.
6. Generated questions are validated and saved as drafts in MongoDB.
7. Instructors review, edit, and publish quizzes.
8. Students enroll in courses and attempt published quizzes.
9. Questions and answer options are randomized.
10. Answers are evaluated on the server, and results are stored for performance tracking.

## Security Considerations

- Passwords are hashed using bcrypt.
- API keys and database credentials are stored in environment variables.
- Instructor registration requires an invitation code.
- Course and quiz operations include ownership checks.
- Students must be enrolled in a course to attempt quizzes.
- Correct answers are stored securely on the server.
- Quiz submissions are validated against the server-side answer key and deadline.

## Future Enhancements

- Semantic similarity-based retrieval using embeddings.
- OCR support for scanned PDF documents.
- Support for additional document formats.
- Detailed student analytics and performance dashboards.
- Question difficulty levels and customizable quiz settings.
- Improved assessment monitoring and reporting.
- Cloud deployment.

## Author

**Mahima Bhugra**

GitHub: [MahimaBhugra](https://github.com/MahimaBhugra)

---

**An AI-driven approach to making learning, assessment creation, and performance tracking more efficient.**
