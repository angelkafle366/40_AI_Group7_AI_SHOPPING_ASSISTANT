from app.service.publicchatservice import PublicChatService


class PublicChatController:

    @staticmethod
    def chat(token, data):
        return PublicChatService.process_message(token, data)

    @staticmethod
    def get_history(token, conversation_id):
        return PublicChatService.get_conversation_history(
            token,
            conversation_id
        )
