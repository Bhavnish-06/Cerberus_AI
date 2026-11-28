import datetime
from DataBase import tasks_collection, contacts_collection
from Config import (
    elevenlabs_client,
    ELEVENLABS_AGENT_ID,
    ELEVENLABS_PHONE_NUMBER_ID
)


def get_field(obj, field, default=None):
    """Read a field from either a dictionary or an SDK object."""
    if isinstance(obj, dict):
        return obj.get(field, default)

    return getattr(obj, field, default)


def execute_pending_calls():

    result = []

    for task in tasks_collection.find({
        "status": "pending",
        "action": "call"
    }):

        try:
            print("Processing task:", task)

            contact = contacts_collection.find_one({
                "name": task.get("name")
            })

            if not contact:
                tasks_collection.update_one(
                    {"_id": task["_id"]},
                    {"$set": {
                        "status": "failed",
                        "call_status": "failed",
                        "error": "Contact not found"
                    }}
                )

                result.append(
                    f"Call failed: Contact {task.get('name')} not found."
                )
                continue

            phone_number = contact.get("phone")

            if not phone_number:
                tasks_collection.update_one(
                    {"_id": task["_id"]},
                    {"$set": {
                        "status": "failed",
                        "call_status": "failed",
                        "error": "Phone number missing"
                    }}
                )

                result.append(
                    f"Call failed: Phone number missing for {task.get('name')}."
                )
                continue

            response = elevenlabs_client.conversational_ai.twilio.outbound_call(
                agent_id=ELEVENLABS_AGENT_ID,
                agent_phone_number_id=ELEVENLABS_PHONE_NUMBER_ID,
                to_number=phone_number,
                conversation_initiation_client_data={
                    "dynamic_variables": {
                        "contact_name": task.get("name", ""),
                        "task_summary": task.get("description", "")
                    }
                }
            )

            tasks_collection.update_one(
                {"_id": task["_id"]},
                {"$set": {
                    "status": "calling",
                    "call_status": "initiated",
                    "called_at": datetime.datetime.now(
                        datetime.timezone.utc
                    ),
                    "conversation_id": response.conversation_id
                }}
            )

            result.append(
                f"Call initiated for {task.get('title')} "
                f"to {task.get('name')}."
            )

        except Exception as e:

            tasks_collection.update_one(
                {"_id": task["_id"]},
                {"$set": {
                    "status": "failed",
                    "call_status": "failed",
                    "error": str(e)
                }}
            )

            result.append(
                f"Call failed for {task.get('title')}: {str(e)}"
            )

    return result if result else ["No Pending Calls"]


def fetch_conversation_status():

    result = []

    for task in tasks_collection.find({
        "status": "calling"
    }):

        try:
            conversation_id = task.get("conversation_id")

            if not conversation_id:
                continue

            conversation = (
                elevenlabs_client.conversational_ai.conversations.get(
                    conversation_id=conversation_id
                )
            )

            conversation_status = get_field(
                conversation, "status", ""
            )

            metadata = get_field(
                conversation, "metadata", {}
            )

            duration = get_field(
                metadata, "call_duration_secs", 0
            ) or 0

            transcript = get_field(
                conversation, "transcript", []
            ) or []

            print(
                "Conversation:", conversation_id,
                "Status:", conversation_status,
                "Duration:", duration,
                "Transcript messages:", len(transcript)
            )

            if conversation_status in ("initiated", "in-progress", "processing"):
                continue

            if conversation_status == "failed":

                tasks_collection.update_one(
                    {"_id": task["_id"]},
                    {"$set": {
                        "status": "failed",
                        "call_status": "failed",
                        "error": "ElevenLabs conversation failed"
                    }}
                )

                result.append(
                    f"Call failed for {task.get('name')}."
                )
                continue

            if conversation_status == "done":

                # No answer: no call duration and no conversation transcript.
                if duration == 0 and len(transcript) == 0:

                    tasks_collection.update_one(
                        {"_id": task["_id"]},
                        {"$set": {
                            "status": "no_answer",
                            "call_status": "no_answer",
                            "call_duration": duration,
                            "error": "The contact did not answer"
                        }}
                    )

                    result.append(
                        f"No answer from {task.get('name')}."
                    )

                else:

                    # Conversation ended, but task completion
                    # still needs to be confirmed.
                    tasks_collection.update_one(
                        {"_id": task["_id"]},
                        {"$set": {
                            "status": "call_ended",
                            "call_status": "ended",
                            "task_status": "awaiting_confirmation",
                            "call_duration": duration
                        }}
                    )

                    result.append(
                        f"Call ended with {task.get('name')}. "
                        "Task completion needs confirmation."
                    )

        except Exception as e:

            print("Status check error:", e)

            result.append(
                f"Could not check {task.get('title')}: {str(e)}"
            )

    return result if result else ["No call status updates."]
