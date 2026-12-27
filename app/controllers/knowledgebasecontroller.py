
import csv
import io
from pathlib import Path

import pymupdf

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
    def extract_text(file_path, extension):

        if extension == ".pdf":
            with pymupdf.open(str(file_path)) as document:
                text = "\n".join(
                    page.get_text("text")
                    for page in document
                )

        else:
            raw_content = file_path.read_bytes()

            decoded_content = raw_content.decode(
                "utf-8-sig",
                errors="replace"
            )

            if extension == ".txt":
                text = decoded_content

            elif extension == ".csv":
                rows = csv.reader(
                    io.StringIO(decoded_content)
                )

                text = "\n".join(
                    " | ".join(cell.strip() for cell in row)
                    for row in rows
                    if any(cell.strip() for cell in row)
                )

            else:
                raise ValueError("Unsupported file type.")

        text = text.strip()

        if not text:
            raise ValueError(
                "No readable text was found in the document."
            )

        return text

    @staticmethod
    def get_sources(user_id, chatbot_id):
        sources = KnowledgeBaseModel.get_sources(
            user_id,
            chatbot_id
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
            "file"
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
            file_path.parent.mkdir(parents=True, exist_ok=True)
            uploaded_file.save(str(file_path))

        except OSError:
            try:
                KnowledgeBaseModel.delete_source(
                    user_id,
                    source["source_id"]
                )
            except Exception:
                current_app.logger.exception(
                    "Unable to remove failed knowledge source record."
                )

            try:
                file_path.unlink(missing_ok=True)
            except OSError:
                current_app.logger.exception(
                    "Unable to remove incomplete knowledge file."
                )

            return {
                "success": False,
                "message": "Unable to store the uploaded document."
            }, 500

        try:
            extracted_text = KnowledgeBaseController.extract_text(
                file_path,
                extension
            )

            updated = KnowledgeBaseModel.update_source_content(
                user_id,
                chatbot_id,
                source["source_id"],
                extracted_text,
                "processed"
            )

            if not updated:
                raise ValueError(
                    "Unable to update the knowledge source."
                )

        except Exception:
            current_app.logger.exception(
                "Knowledge document text extraction failed."
            )

            try:
                KnowledgeBaseModel.update_source_content(
                    user_id,
                    chatbot_id,
                    source["source_id"],
                    "",
                    "failed"
                )
            except Exception:
                current_app.logger.exception(
                    "Unable to update knowledge source failure status."
                )

            return {
                "success": False,
                "message": (
                    "Document uploaded, but text extraction failed. "
                    "Please check that the document contains readable text."
                )
            }, 422

        return {
            "success": True,
            "message": "Document uploaded and processed successfully.",
            "source": {
                "source_id": source["source_id"],
                "name": source["name"],
                "source_type": source["source_type"],
                "status": "processed"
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

        extension = Path(source["source_name"]).suffix.lower()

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
