
import chromadb

from config.settings import CHROMA_PATH


chroma_client = chromadb.PersistentClient(
    path=CHROMA_PATH
)

collection = chroma_client.get_or_create_collection(
    name="course_materials",
    metadata={
        "description": "Stores course material text embeddings"
    }
)


def test_chroma_connection():

    try:

        collections = chroma_client.list_collections()

        collection_names = [
            item.name if hasattr(item, "name") else str(item)
            for item in collections
        ]

        return {
            "success": True,
            "message": "ChromaDB connected successfully!",
            "collections": collection_names
        }

    except Exception as error:

        return {
            "success": False,
            "message": str(error)
        }
