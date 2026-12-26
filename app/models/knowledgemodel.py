from datetime import datetime
import uuid


class KnowledgeModel:

    knowledge_gaps = []

    @classmethod
    def record_knowledge_gap(cls, question, shopper_id=None,
                             reason="No suitable answer found"):

        gap = {
            "id": str(uuid.uuid4()),
            "question": question,
            "shopper_id": shopper_id,
            "reason": reason,
            "status": "unreviewed",
            "staff_answer": None,
            "created_at": datetime.now().isoformat()
        }

        cls.knowledge_gaps.append(gap)

        return gap

    @classmethod
    def get_all_knowledge_gaps(cls):
        return cls.knowledge_gaps

    @classmethod
    def get_knowledge_gap_by_id(cls, gap_id):

        for gap in cls.knowledge_gaps:

            if gap["id"] == gap_id:
                return gap

        return None

    @classmethod
    def update_knowledge_gap(cls, gap_id, staff_answer):

        gap = cls.get_knowledge_gap_by_id(gap_id)

        if gap is None:
            return None

        gap["staff_answer"] = staff_answer
        gap["status"] = "reviewed"

        return gap