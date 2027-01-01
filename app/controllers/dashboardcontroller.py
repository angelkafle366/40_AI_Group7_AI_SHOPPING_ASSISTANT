from app.models.dashboardmodel import DashboardModel


class DashboardController:

    @staticmethod
    def get_overview(user_id):

        if not user_id:
            return None

        return DashboardModel.get_overview(user_id)

    @staticmethod
    def get_admin_overview():
        return DashboardModel.get_admin_overview()