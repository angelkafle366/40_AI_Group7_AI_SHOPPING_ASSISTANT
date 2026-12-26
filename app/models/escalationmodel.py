from datetime import datetime
import uuid


class EscalationModel:

    escalations = []

    @classmethod
    def create_escalation(cls, question, shopper_id=None,
                          reason="Unresolved query"):

        escalation = {
            "id": str(uuid.uuid4()),
            "question": question,
            "shopper_id": shopper_id,
            "reason": reason,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }

        cls.escalations.append(escalation)

        return escalation

    @classmethod
    def get_all_escalations(cls):
        return cls.escalations

    @classmethod
    def get_escalation_by_id(cls, escalation_id):

        for escalation in cls.escalations:
            if escalation["id"] == escalation_id:
                return escalation

        return None

    @classmethod
    def update_escalation_status(cls, escalation_id, status):

        escalation = cls.get_escalation_by_id(escalation_id)

        if escalation is None:
            return None

        escalation["status"] = status

        return escalation