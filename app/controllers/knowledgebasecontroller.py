from pathlib import Path
from werkzeug.utils import secure_filename
from flask import current_app

from app.models.knowledgebasemodel import KnowledgeBaseModel


class KnowledgeBaseController:

    ALLOWED_EXTENSIONS = {".pdf", ".csv", ".txt"}

    MAX_FILE_SIZE = 10 * 1024 * 1024

    @staticmethod
    def get_storage_path(business_id, chatbot_id, source_id, extension):

        storage_folder = (
            Path(current_app.instance_path)
            / "knowledge_uploads"
            / str(business_id)
            / str(chatbot_id)
        )

        return storage_folder / f"{source_id}{extension}"


    @staticmethod
    def get_sources(user_id, chatbot_id):

        sources = KnowledgeBaseModel.get_sources(
            user_id, chatbot_id
        )

        if sources is None:
            return {
                "success": False,
                "message": "Chatbot not found in your workspace."
            }, 404

        return {
            "success": True,
            "sources": sources
        }, 200


    @staticmethod
    def upload_source(user_id, chatbot_id, uploaded_file):

        if not uploaded_file or not uploaded_file.filename:
            return {
                "success": False,
                "message": "Please select a document."
            }, 400

        filename = secure_filename(uploaded_file.filename)

        if not filename:
            return {
                "success": False,
                "message": "Invalid filename."
            }, 400

        extension = Path(filename).suffix.lower()

        if extension not in KnowledgeBaseController.ALLOWED_EXTENSIONS:
            return {
                "success": False,
                "message": "Only PDF, CSV and TXT files are allowed."
            }, 400

        # Check actual uploaded file size.
        try:
            uploaded_file.stream.seek(0, 2)
            file_size = uploaded_file.stream.tell()
            uploaded_file.stream.seek(0)
        except (OSError, AttributeError):
            return {
                "success": False,
                "message": "Unable to read the uploaded file."
            }, 400

        if file_size == 0:
            return {
                "success": False,
                "message": "The selected file is empty."
            }, 400

        if file_size > KnowledgeBaseController.MAX_FILE_SIZE:
            return {
                "success": False,
                "message": "Maximum file size is 10 MB."
            }, 400

        # Basic PDF signature validation.
        if extension == ".pdf":
            signature = uploaded_file.stream.read(5)
            uploaded_file.stream.seek(0)

            if signature != b"%PDF-":
                return {
                    "success": False,
                    "message": "The uploaded file is not a valid PDF."
                }, 400

        source = KnowledgeBaseModel.create_source(
            user_id,
            chatbot_id,
            filename,
            extension.lstrip(".")
        )

        if source is None:
            return {
                "success": False,
                "message": "Chatbot not found in your workspace."
            }, 404

        file_path = KnowledgeBaseController.get_storage_path(
            source["business_id"],
            source["chatbot_id"],
            source["source_id"],
            extension
        )

        try:

            file_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            uploaded_file.save(str(file_path))

        except OSError:

            # Remove the database record if file storage fails.
            uploaded_file.close()

            deleted_source = KnowledgeBaseModel.delete_source(
                user_id,
                source["source_id"]
            )

            if file_path.exists():
                file_path.unlink()

            return {
                "success": False,
                "message": "Unable to store the uploaded document."
            }, 500

        return {
            "success": True,
            "message": "Document uploaded successfully.",
            "source": {
                "source_id": source["source_id"],
                "name": source["name"],
                "source_type": source["source_type"],
                "status": source["status"]
            }
        }, 201


    @staticmethod
    def delete_source(user_id, source_id):

        source = KnowledgeBaseModel.delete_source(
            user_id,
            source_id
        )

        if source is None:
            return {
                "success": False,
                "message": "Document not found in your workspace."
            }, 404

        extension = "." + source["source_type"].lower()

        file_path = KnowledgeBaseController.get_storage_path(
            source["business_id"],
            source["chatbot_id"],
            source["source_id"],
            extension
        )

        try:
            file_path.unlink(missing_ok=True)

        except OSError:
            current_app.logger.exception(
                "Unable to remove uploaded knowledge file."
            )

        return {
            "success": True,
            "message": "Knowledge document deleted successfully."
        }, 200