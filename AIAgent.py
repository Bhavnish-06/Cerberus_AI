# Saves data into Database
from DataBase import DBHelper
from Config import gemini_client
from google.genai import types
import json
import datetime


# DB Initialization
db_helper = DBHelper()
db_helper.select_collection(collection_name="tasks")

# Save the Task in MongoDB
def save_task(task):

    task["status"] = "pending"
    task["created_at"] = datetime.datetime.now()

    db_helper.save(task)

    result = (
        f"Task saved successfully as **pending** \n\n"
        f"**Action:** {task['action']} \n\n"
        f"**Title:** {task['title']} \n\n"
        f"**Contact Name:** {task.get('name', 'Not provided')} \n\n"
        f"**Description:** {task['description']} \n\n"
    )

    return result


# Gemini tool definition
save_task_tool = types.FunctionDeclaration(
    name="save_task",
    description="Save a task in MongoDB Atlas based on the user's request.",
    parameters=types.Schema(
        type="OBJECT",
        properties={
            "title": types.Schema(
                type="STRING",
                description="Title of the task."
            ),
            "description": types.Schema(
                type="STRING",
                description="Description of the task."
            ),
            "name": types.Schema(
                type="STRING",
                description="Name of the contact person, if provided."
            ),
            "action": types.Schema(
                type="STRING",
                enum=["call", "email", "message", "other"],
                description="Action of the task."
            ),
        },
        required=["title", "description", "action"],
    ),
)

tools = types.Tool(
    function_declarations=[save_task_tool]
)


def agentic_save(input_list):
    user_text = input_list[0]["content"]
    response = gemini_client.models.generate_content(
        model="gemini-3.6-flash",
        contents=user_text,
        config=types.GenerateContentConfig(
            tools=[tools]
        )
    )
    result = "Sorry, I cannot process your request."

    if response.function_calls:

        function_call = response.function_calls[0]

        function_name = function_call.name

        arguments = dict(function_call.args)

        if function_name == "save_task":

            # Save original user message
            arguments["user_original_text"] = user_text

            # Save task in MongoDB
            result = save_task(arguments)
        elif function_name == "update_task":
            pass

        elif function_name == "delete_task":
            pass

        elif function_name == "list_tasks":
            pass
    elif response.text:
        result = response.text
    return result