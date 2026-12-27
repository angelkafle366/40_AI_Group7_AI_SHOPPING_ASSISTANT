
from datetime import date, timedelta, datetime

from app.models.analyticsmodel import AnalyticsModel


class AnalyticsController:

    @staticmethod
    def get_analytics(user_id, period="30days"):

        if not user_id:
            return None

        today = date.today()

        # Determine the selected date range.
        if period == "today":
            start_date = today
            end_date = today + timedelta(days=1)

        elif period == "7days":
            start_date = today - timedelta(days=6)
            end_date = today + timedelta(days=1)

        elif period == "30days":
            start_date = today - timedelta(days=29)
            end_date = today + timedelta(days=1)

        elif period == "month":
            start_date = today.replace(day=1)

            if today.month == 12:
                end_date = date(today.year + 1, 1, 1)
            else:
                end_date = date(today.year, today.month + 1, 1)

        else:
            return None

        today_start = datetime.combine(today, datetime.min.time())
        tomorrow = today_start + timedelta(days=1)

        start_datetime = datetime.combine(
            start_date,
            datetime.min.time()
        )

        end_datetime = datetime.combine(
            end_date,
            datetime.min.time()
        )

        analytics = AnalyticsModel.get_analytics(
            user_id,
            start_datetime,
            end_datetime,
            today_start,
            tomorrow
        )

        if analytics is None:
            return None

        analytics["period"] = period
        analytics["date_range"] = {
            "start": start_date.isoformat(),
            "end": (end_date - timedelta(days=1)).isoformat()
        }

        return analytics
