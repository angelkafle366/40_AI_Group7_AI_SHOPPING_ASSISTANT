from datetime import datetime
import uuid


class LeadModel:

    leads = []

    @classmethod
    def create_lead(cls, name, email, phone="", message="",
                    consent=False, request_type="support"):

        lead = {
            "id": str(uuid.uuid4()),
            "name": name,
            "email": email,
            "phone": phone,
            "message": message,
            "consent": consent,
            "request_type": request_type,
            "status": "new",
            "created_at": datetime.now().isoformat()
        }

        cls.leads.append(lead)

        return lead

    @classmethod
    def get_all_leads(cls):
        return cls.leads

    @classmethod
    def get_lead_by_id(cls, lead_id):

        for lead in cls.leads:
            if lead["id"] == lead_id:
                return lead

        return None

    @classmethod
    def update_lead_status(cls, lead_id, status):

        lead = cls.get_lead_by_id(lead_id)

        if lead is None:
            return None

        lead["status"] = status

        return lead