from functools import lru_cache
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config.settings import MONGO_URI, DATABASE_NAME


@lru_cache(maxsize=1)
def get_mongo_client():
    return MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000
    )


def get_database():
    return get_mongo_client()[DATABASE_NAME]


def get_collection(collection_name):
    return get_database()[collection_name]


def test_mongodb_connection():
    try:
        get_mongo_client().admin.command("ping")

        return {
            "success": True,
            "message": "MongoDB connected successfully!"
        }

    except PyMongoError as error:
        return {
            "success": False,
            "message": str(error)
        }