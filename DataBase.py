
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from pymongo.errors import PyMongoError
from Config import MONGODB_URI
import json
import os
import sys

print(sys.executable, '\n~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~')

# ---------------------------------
# MongoDB Connection
# ---------------------------------

mongo_client = MongoClient(
    MONGODB_URI,
    server_api=ServerApi('1')
)

db = mongo_client["Training_2026"]

tasks_collection = db["tasks"]
contacts_collection = db["Contacts"]


# ---------------------------------
# DBHelper Class
# ---------------------------------

class DBHelper:

    def __init__(self, db_name="Training_2026"):
        self.client = mongo_client
        self.db = self.client[db_name]
        self.collection = None

        print('[DBHelper] Connection Created ✅')

    def select_collection(self, collection_name='Users'):
        self.collection = self.db[collection_name]
        print('[DBHelper] Collection Selected:', collection_name)

    def save(self, document):
        result = self.collection.insert_one(document)
        print('[DBHelper] Document Saved ✅')
        print('Id is:', result.inserted_id)
        return result.inserted_id

    def save_many(self, documents):
        if not documents:
            return []

        result = self.collection.insert_many(documents)
        print('[DBHelper] Documents Saved ✅')
        return result.inserted_ids

    # Retrieve documents from MongoDB
    def retrieve(self, condition=None):
        if condition is None:
            condition = {}

        result = self.collection.find(condition)
        print('[DBHelper] Documents Retrieved')
        return result

    def update(self, condition=None, document_to_update=None):
        if condition is None:
            condition = {}

        if document_to_update is None:
            document_to_update = {}

        result = self.collection.update_one(
            condition,
            {'$set': document_to_update}
        )

        print('[DBHelper] Document Updated:', result.modified_count)
        return result

    def delete(self, condition):
        result = self.collection.delete_one(condition)
        print('[DBHelper] Document Deleted:', result.deleted_count)
        return result


# ---------------------------------
# Get Tasks
# ---------------------------------

def get_tasks(query=None):
    """
    Retrieve tasks from MongoDB.
    If no query is provided, retrieve all tasks.
    """

    if query is None:
        query = {}

    return list(
        tasks_collection.find(query).sort("_id", -1)
    )


# ---------------------------------
# Save Contacts
# ---------------------------------

def save_contacts():
    """
    Save contacts from Contacts.json.
    Update existing contacts instead of inserting duplicates.
    """

    file_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "Contacts.json"
    )

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            contacts_dictionary = json.load(file)

        contacts_to_save = contacts_dictionary.get("contacts", [])

        for contact in contacts_to_save:
            if not contact.get("name"):
                continue

            contacts_collection.update_one(
                {"name": contact["name"]},
                {"$set": contact},
                upsert=True
            )

        print('Contacts Saved Successfully ✅')

    except FileNotFoundError:
        print("Contacts.json file not found!")

    except (json.JSONDecodeError, PyMongoError) as error:
        print("Unable to save contacts:", error)
