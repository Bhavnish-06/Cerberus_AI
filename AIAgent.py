 # Saves and manages tasks in MongoDB
from DataBase import DBHelper
from Config import gemini_client
from google.genai import types
import datetime
import time


# DATABASE INITIALIZATION
db_helper = None

def get_db_helper():
    global db_helper

    if db_helper is None:
        db_helper = DBHelper()
        db_helper.select_collection(collection_name="tasks")

    return db_helper


# --------------------------------------------------
# TASK VALIDATION
# --------------------------------------------------

def validate_task(task):

    required_fields = ["title", "description", "action"]

    for field in required_fields:
        if not task.get(field):
            raise ValueError(f"Missing required field: {field}")

    if task["action"] not in ["call", "email", "message", "other"]:
        raise ValueError("Invalid task action.")

    for field in ["title", "description", "action", "name"]:
        if field in task and not isinstance(task[field], str):
            raise ValueError(f"{field} must be a string.")

    return True


# --------------------------------------------------
# SAVE TASK
# --------------------------------------------------

def save_task(task):

    try:
        validate_task(task)

        task["status"] = "pending"
        task["created_at"] = datetime.datetime.now(
            datetime.timezone.utc
        )

        get_db_helper().save(task)

        return (
            "Task saved successfully as **pending**!\n\n"
            f"**Action:** {task['action']}\n\n"
            f"**Title:** {task['title']}\n\n"
            f"**Contact Name:** {task.get('name', '') or 'Not provided'}\n\n"
            f"**Description:** {task['description']}"
        )

    except Exception as e:
        return f"Unable to save task: {str(e)}"


# --------------------------------------------------
# UPDATE TASK
# --------------------------------------------------

def update_task(title, name="", new_title=None,
                description=None, action=None):

    try:
        collection = get_db_helper().collection

        condition = {"title": title}

        if name:
            condition["name"] = name

        updates = {}

        if new_title:
            updates["title"] = new_title

        if description:
            updates["description"] = description

        if action:
            if action not in ["call", "email", "message", "other"]:
                return "Invalid task action."

            updates["action"] = action

        if not updates:
            return "No changes provided for updating the task."

        updates["updated_at"] = datetime.datetime.now(
            datetime.timezone.utc
        )

        result = collection.update_one(
            condition,
            {"$set": updates}
        )

        if result.matched_count == 0:
            return f"No task found with title: {title}"

        return f"Task '{title}' updated successfully!"

    except Exception as e:
        return f"Unable to update task: {str(e)}"


# --------------------------------------------------
# DELETE TASK
# --------------------------------------------------

def delete_task(title, name=""):

    try:
        collection = get_db_helper().collection

        condition = {"title": title}

        if name:
            condition["name"] = name

        result = collection.delete_one(condition)

        if result.deleted_count == 0:
            return f"No task found with title: {title}"

        return f"Task '{title}' deleted successfully!"

    except Exception as e:
        return f"Unable to delete task: {str(e)}"


# --------------------------------------------------
# LIST TASKS
# --------------------------------------------------

def list_tasks(status=None):

    try:
        collection = get_db_helper().collection

        condition = {}

        if status:
            if status not in ["pending", "calling", "completed", "failed"]:
                return "Invalid task status."

            condition["status"] = status

        tasks = list(
            collection.find(condition).sort("created_at", -1)
        )

        if not tasks:
            return "No tasks found."

        result = "### Your Tasks\n\n"

        for index, task in enumerate(tasks, start=1):

            result += (
                f"**{index}. {task.get('title', 'Untitled')}**\n\n"
                f"- Action: {task.get('action', 'Not specified')}\n"
                f"- Contact: {task.get('name', 'Not provided')}\n"
                f"- Status: {task.get('status', 'Unknown')}\n"
                f"- Description: {task.get('description', '')}\n\n"
            )

        return result

    except Exception as e:
        return f"Unable to retrieve tasks: {str(e)}"


# --------------------------------------------------
# GEMINI FUNCTION DECLARATIONS
# --------------------------------------------------

save_task_tool = types.FunctionDeclaration(
    name="save_task",
    description="Create and save a new task in MongoDB.",
    parameters=types.Schema(
        type="OBJECT",
        properties={
            "title": types.Schema(
                type="STRING",
                description="Short title of the task."
            ),
            "description": types.Schema(
                type="STRING",
                description="Complete task details."
            ),
            "name": types.Schema(
                type="STRING",
                description="Contact person's name, if provided."
            ),
            "action": types.Schema(
                type="STRING",
                enum=["call", "email", "message", "other"],
                description="Action required for the task."
            )
        },
        required=["title", "description", "action"]
    )
)


update_task_tool = types.FunctionDeclaration(
    name="update_task",
    description="Update an existing task using its exact current title.",
    parameters=types.Schema(
        type="OBJECT",
        properties={
            "title": types.Schema(
                type="STRING",
                description="Exact current title of the task."
            ),
            "name": types.Schema(
                type="STRING",
                description="Contact name to identify the task if needed."
            ),
            "new_title": types.Schema(
                type="STRING",
                description="New title, if it needs changing."
            ),
            "description": types.Schema(
                type="STRING",
                description="New description, if it needs changing."
            ),
            "action": types.Schema(
                type="STRING",
                enum=["call", "email", "message", "other"],
                description="New action, if it needs changing."
            )
        },
        required=["title"]
    )
)


delete_task_tool = types.FunctionDeclaration(
    name="delete_task",
    description="Delete an existing task using its exact title.",
    parameters=types.Schema(
        type="OBJECT",
        properties={
            "title": types.Schema(
                type="STRING",
                description="Exact title of the task to delete."
            ),
            "name": types.Schema(
                type="STRING",
                description="Contact name to identify the task if needed."
            )
        },
        required=["title"]
    )
)


list_tasks_tool = types.FunctionDeclaration(
    name="list_tasks",
    description="Retrieve saved tasks. Optionally filter by status.",
    parameters=types.Schema(
        type="OBJECT",
        properties={
            "status": types.Schema(
                type="STRING",
                enum=["pending", "calling", "completed", "failed"],
                description="Optional task status filter."
            )
        }
    )
)


tools = types.Tool(
    function_declarations=[
        save_task_tool,
        update_task_tool,
        delete_task_tool,
        list_tasks_tool
    ]
)


# --------------------------------------------------
# EXTRACT USER TEXT
# --------------------------------------------------

def extract_user_text(input_list):

    if isinstance(input_list, str):
        return input_list.strip()

    if isinstance(input_list, list):

        messages = []

        for item in input_list:

            if isinstance(item, dict):

                content = item.get("content")

                if content is not None:
                    messages.append(str(content))

            else:
                messages.append(str(item))

        return "\n".join(messages).strip()

    if input_list is None:
        return ""

    return str(input_list).strip()


# --------------------------------------------------
# EXECUTE GEMINI FUNCTION CALLS
# --------------------------------------------------

def execute_function(function_call, user_text):

    function_name = function_call.name
    arguments = dict(function_call.args or {})

    try:

        if function_name == "save_task":

            arguments["name"] = arguments.get("name") or ""
            arguments["user_original_text"] = user_text

            return save_task(arguments)

        elif function_name == "update_task":

            return update_task(**arguments)

        elif function_name == "delete_task":

            return delete_task(**arguments)

        elif function_name == "list_tasks":

            return list_tasks(**arguments)

        else:

            return f"Unknown function: {function_name}"

    except Exception as e:

        return f"Function execution failed: {str(e)}"


# --------------------------------------------------
# MAIN CERBERUS AGENT
# --------------------------------------------------

def agentic_save(input_list):

    user_text = extract_user_text(input_list)

    if not user_text:
        return "Please enter a task."

    prompt = f"""
You are CERBERUS, an intelligent AI task delegation assistant.

Your job is to help users organize and manage their tasks.

You can perform four operations:

1. SAVE TASK:
   Use save_task when the user wants to create a new task.

2. UPDATE TASK:
   Use update_task when the user wants to modify an existing task.
   Always identify the exact existing task title.

3. DELETE TASK:
   Use delete_task when the user wants to remove a task.
   Never delete a task unless the user clearly requests deletion.

4. LIST TASKS:
   Use list_tasks when the user wants to see their saved tasks.
   You can filter by pending, calling, completed or failed status.

IMPORTANT INSTRUCTIONS:

1. Understand the user's request before selecting a function.
2. Never invent information that the user has not provided.
3. Keep task titles short and descriptions clear.
4. If a person's name is provided, save it separately.
5. If a phone number is provided, include it in the description.
6. Use "other" for activities that are not calls, emails or messages.
7. Do not claim an operation succeeded unless its function
   actually executed successfully.
8. Execute only the operation requested by the user.
9. If an update or delete request is ambiguous, ask for clarification.
10. Do not create a new task when the user wants to update an existing one.
11. For updates, provide only the fields that should change.
12. Do not initiate phone calls directly. Saving a call task is
    separate from executing it.

If important information is missing for a new task,
ask the user for clarification instead of inventing details.

Communicate in simple, polite language.

USER'S REQUEST:

{user_text}
"""
    
    # Gemini API call with automatic retry
    response = None
    max_retries = 3

    for attempt in range(max_retries):

        try:
            response = gemini_client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[tools]
                )
            )

            break

        except Exception as e:

            error_message = str(e).upper()

            retryable_errors = [
                "503",
                "UNAVAILABLE",
                "429",
                "RESOURCE_EXHAUSTED",
                "500",
                "INTERNAL",
                "502",
                "504"
            ]

            should_retry = any(
                error in error_message
                for error in retryable_errors
            )

            if should_retry and attempt < max_retries - 1:

                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                return (
                    "Cerberus encountered a Gemini API error.\n\n"
                    f"Error: {str(e)}"
                )

    if not response:
        return "Cerberus could not process your request."

    # Handle function calls
    function_calls = response.function_calls

    if function_calls:

        results = []

        for function_call in function_calls:

            result = execute_function(
                function_call,
                user_text
            )

            results.append(result)

        return "\n\n".join(results)

    # Handle normal text response
    if response.text:
        return response.text

    return "Sorry, Cerberus could not process your request."

