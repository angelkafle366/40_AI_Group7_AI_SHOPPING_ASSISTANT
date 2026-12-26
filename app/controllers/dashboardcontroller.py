from app.models.dashboardmodel import DashboardModel


class DashboardController:

    @staticmethod
    def get_overview(user_id):

        if not user_id:
            return None

        return DashboardModel.get_overview(user_id)