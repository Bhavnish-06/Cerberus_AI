from pymongo import MongoClient
from pymongo.server_api import ServerApi
from Config import MONGODB_URI
import json
import sys
print(sys.executable ,'\n~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~' )


class DBHelper:

    def __init__(self,db_name = 'Training_2026'):
        self.client = MongoClient(MONGODB_URI, server_api=ServerApi('1'))
        self.db = self.client[db_name]
        print('[DBHelper] Connection Created ✅')

    def select_collection(self,collection_name = 'Users'):
        self.collection = self.db[collection_name]
        print('[DBHelper] Collection Selected: ' , collection_name)

    def save(self , document):
        inserted_id = self.collection.insert_one(document)
        print('[DBHelper] Document Saved ✅\n Id is: ',inserted_id)

    def save_many(self , documents):
            inserted_id = self.collection.insert_many(documents)
            print('[DBHelper] Documents Saved ✅')
    
    # retrieve can be anyname of your choice eg: fetch,query 
    def retrieve(self,condition=None):
        # result = self.collection.find()
        result = self.collection.find(condition)   # when we want to fetch conditional data
        print('[DBHelper] Document Retrieved Result is: ',result)
        
        for document in result:
            print(document)
    
    def update(self,condition=None,document_to_update=None):
        result = self.collection.update_one(
            condition,{
                '$set' : document_to_update
            }
        )
        print('[DBHelper] Document Updated' , result)

    def delete(self,condition):
        result = self.collection.delete_one(condition)
        print('[DBHelper] Document Deleted' , result)


# extra fucntion outside of class to save contacts
def save_contacts():
    with open('Contacts.json', 'r') as file:
        contacts = file.read()
    contacts_dictionary = json.loads(contacts)
    print(contacts_dictionary,type(contacts_dictionary))
    # Capture list of contacts from JSON
    contacts_to_save = contacts_dictionary['contacts']

    db = DBHelper()
    db.select_collection('Contacts')
    db.save_many(contacts_to_save)
    print('Contacts Saved Successfully ✅')