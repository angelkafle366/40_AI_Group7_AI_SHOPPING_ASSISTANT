from flask import Blueprint, jsonify, session, current_app
import pymysql

from app.controllers.dashboardcontroller import DashboardController


dashboard_api_bp = Blueprint(
    "dashboard_api",
    __name__,
    url_prefix="/api/dashboard"
)


@dashboard_api_bp.route("/overview", methods=["GET"])
def get_dashboard_overview():

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in to access your dashboard."
        }), 401

    try:
        overview = DashboardController.get_overview(user_id)

        if overview is None:
            return jsonify({
                "success": False,
                "message": "No workspace was found for this account."
            }), 404

        return jsonify({
            "success": True,
            "dashboard": overview
        }), 200

    except pymysql.MySQLError:
        current_app.logger.exception(
            "Dashboard database query failed."
        )

        return jsonify({
            "success": False,
            "message": "Unable to load dashboard information."
        }), 500