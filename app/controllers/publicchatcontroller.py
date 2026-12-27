from app.service.publicchatservice import PublicChatService


class PublicChatController:

    @staticmethod
    def chat(token, data):
        return PublicChatService.process_message(token, data)
