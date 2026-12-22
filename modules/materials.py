
import os
import uuid
from datetime import datetime, timezone

from database.mongodb import get_collection
from database.chromadb import collection

from services.document_processor import (
    extract_document_text,
    split_text_into_chunks
)


materials_collection = get_collection("materials")
courses_collection = get_collection("courses")


# Create an index for faster course material retrieval
materials_collection.create_index("course_id")


def upload_course_material(
    uploaded_file,
    course_id,
    instructor_id
):

    # Verify that the instructor owns the course
    from bson import ObjectId

    course = courses_collection.find_one({
        "_id": ObjectId(course_id),
        "instructor_id": instructor_id
    })

    if not course:
        return False, "Course not found or access denied."

    filename = os.path.basename(uploaded_file.name)

    extension = filename.rsplit(".", 1)[-1].lower()

    if extension not in ["pdf", "docx"]:
        return False, "Only PDF and DOCX files are supported."

    file_size = len(uploaded_file.getbuffer())

    if file_size == 0:
        return False, "The uploaded file is empty."

    if file_size > 10 * 1024 * 1024:
        return False, "File size cannot exceed 10 MB."

    material_id = str(uuid.uuid4())

    upload_folder = "uploads"
    os.makedirs(upload_folder, exist_ok=True)

    stored_filename = f"{material_id}.{extension}"

    file_path = os.path.join(
        upload_folder,
        stored_filename
    )

    try:

        # Save uploaded document
        with open(file_path, "wb") as file:
            file.write(uploaded_file.getbuffer())

        # Extract document text
        extracted_text = extract_document_text(
            file_path,
            extension
        )

        if not extracted_text.strip():
            raise ValueError(
                "No readable text found in the document. "
                "The PDF may be scanned or image-based."
            )

        # Divide text into chunks
        chunks = split_text_into_chunks(
            extracted_text,
            chunk_size=1000,
            overlap=150
        )

        # Prepare unique IDs and metadata for ChromaDB
        chunk_ids = [
            f"{material_id}_{index}"
            for index in range(len(chunks))
        ]

        metadatas = [
            {
                "material_id": material_id,
                "course_id": course_id,
                "instructor_id": instructor_id,
                "chunk_number": index,
                "filename": filename
            }
            for index in range(len(chunks))
        ]

        # Store chunks in ChromaDB
        collection.add(
            ids=chunk_ids,
            documents=chunks,
            metadatas=metadatas
        )

        # Store document details in MongoDB
        material = {
            "material_id": material_id,
            "course_id": course_id,
            "instructor_id": instructor_id,
            "filename": filename,
            "file_path": file_path,
            "file_type": extension,
            "chunk_count": len(chunks),
            "uploaded_at": datetime.now(timezone.utc)
        }

        materials_collection.insert_one(material)

        return True, (
            f"Material uploaded successfully! "
            f"{len(chunks)} text chunks stored in ChromaDB."
        )

    except Exception as error:

        # Remove partially stored data if an error occurs
        try:
            collection.delete(
                where={"material_id": material_id}
            )
        except Exception:
            pass

        if os.path.exists(file_path):
            os.remove(file_path)

        return False, f"Material upload failed: {error}"


def get_course_materials(course_id):

    return list(
        materials_collection.find({
            "course_id": course_id
        }).sort("uploaded_at", -1)
    )
