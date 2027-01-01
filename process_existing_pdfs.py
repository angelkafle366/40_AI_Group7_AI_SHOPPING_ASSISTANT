from pathlib import Path

from app import create_app
from app.controllers.knowledgebasecontroller import KnowledgeBaseController
from app.models.knowledgebasemodel import KnowledgeBaseModel

app = create_app()

with app.app_context():
    for source_id in [1, 2]:

        file_path = (
            Path(app.instance_path)
            / "knowledge_uploads"
            / "1"
            / "1"
            / f"{source_id}.pdf"
        )

        print(f"\nProcessing source {source_id}...")

        if not file_path.exists():
            print("ERROR: PDF file not found:", file_path)
            continue

        extracted_text = KnowledgeBaseController.extract_text(
            file_path, ".pdf"
        )

        updated = KnowledgeBaseModel.update_source_content(
            1,
            1,
            source_id,
            extracted_text,
            "processed"
        )

        if updated:
            print("SUCCESS")
            print("Extracted characters:", len(extracted_text))
            print("Status: processed")
        else:
            print("FAILED: Could not update database record.")
