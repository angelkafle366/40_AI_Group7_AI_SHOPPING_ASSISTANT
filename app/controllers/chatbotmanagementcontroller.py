from app.models.chatbotmanagementmodel import ChatbotManagementModel


class ChatbotManagementController:

    @staticmethod
    def get_chatbots(user_id):

        chatbots = ChatbotManagementModel.get_all_chatbots(user_id)

        if chatbots is None:
            return {
                "success": False,
                "message": "No business workspace found."
            }, 404

        return {
            "success": True,
            "chatbots": chatbots
        }, 200


    @staticmethod
    def create_chatbot(user_id, data):

        if not isinstance(data, dict):
            return {
                "success": False,
                "message": "Invalid request data."
            }, 400

        name = data.get("name", "")

        if not isinstance(name, str) or not name.strip():
            return {
                "success": False,
                "message": "Chatbot name is required."
            }, 400

        name = name.strip()

        if len(name) > 150:
            return {
                "success": False,
                "message": "Chatbot name cannot exceed 150 characters."
            }, 400

        description = data.get("description", "")

        if description is None:
            description = ""

        if not isinstance(description, str):
            return {
                "success": False,
                "message": "Invalid chatbot description."
            }, 400

        if len(description) > 1000:
            return {
                "success": False,
                "message": "Description cannot exceed 1000 characters."
            }, 400

        chatbot = ChatbotManagementModel.create_chatbot(
            user_id,
            name,
            description.strip()
        )

        if chatbot is None:
            return {
                "success": False,
                "message": "No business workspace found."
            }, 404

        return {
            "success": True,
            "message": "Chatbot created successfully.",
            "chatbot": chatbot
        }, 201


    @staticmethod
    def update_chatbot(user_id, chatbot_id, data):

        if not isinstance(data, dict):
            return {
                "success": False,
                "message": "Invalid request data."
            }, 400

        name = data.get("name", "")

        if not isinstance(name, str) or not name.strip():
            return {
                "success": False,
                "message": "Chatbot name is required."
            }, 400

        name = name.strip()

        if len(name) > 150:
            return {
                "success": False,
                "message": "Chatbot name cannot exceed 150 characters."
            }, 400

        description = data.get("description", "")

        if description is None:
            description = ""

        if not isinstance(description, str) or len(description) > 1000:
            return {
                "success": False,
                "message": "Invalid chatbot description."
            }, 400

        chatbot = ChatbotManagementModel.update_chatbot(
            user_id,
            chatbot_id,
            name,
            description.strip()
        )

        if chatbot is None:
            return {
                "success": False,
                "message": "Chatbot not found in your workspace."
            }, 404

        return {
            "success": True,
            "message": "Chatbot updated successfully.",
            "chatbot": chatbot
        }, 200


    @staticmethod
    def update_status(user_id, chatbot_id, data):

        if not isinstance(data, dict):
            return {
                "success": False,
                "message": "Invalid request data."
            }, 400

        status = data.get("status")

        allowed_statuses = ["active", "inactive"]

        if status not in allowed_statuses:
            return {
                "success": False,
                "message": "Status must be active or paused."
            }, 400

        chatbot = ChatbotManagementModel.update_chatbot_status(
            user_id,
            chatbot_id,
            status
        )

        if chatbot is None:
            return {
                "success": False,
                "message": "Chatbot not found in your workspace."
            }, 404

        return {
            "success": True,
            "message": "Chatbot status updated successfully.",
            "chatbot": chatbot
        }, 200


    @staticmethod
    def delete_chatbot(user_id, chatbot_id):

        deleted = ChatbotManagementModel.delete_chatbot(
            user_id,
            chatbot_id
        )

        if not deleted:
            return {
                "success": False,
                "message": "Chatbot not found in your workspace."
            }, 404

        return {
            "success": True,
            "message": "Chatbot deleted successfully."
        }, 200