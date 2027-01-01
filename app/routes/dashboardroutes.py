from flask import Blueprint, jsonify, session, current_app
import pymysql

from app.auth import login_required
from app.controllers.dashboardcontroller import DashboardController


dashboard_api_bp = Blueprint(
    "dashboard_api",
    __name__,
    url_prefix="/api/dashboard"
)


@dashboard_api_bp.route("/overview", methods=["GET"])
@login_required(api=True)
def get_dashboard_overview():
    user_id = session.get("user_id")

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


@dashboard_api_bp.route("/admin/overview", methods=["GET"])
@login_required(api=True, role="admin")
def get_admin_dashboard_overview():

    try:
        overview = DashboardController.get_admin_overview()

        return jsonify({
            "success": True,
            "dashboard": overview
        }), 200

    except pymysql.MySQLError:
        current_app.logger.exception(
            "Admin dashboard database query failed."
        )

        return jsonify({
            "success": False,
            "message": "Unable to load admin dashboard information."
        }), 500


@dashboard_api_bp.route("/admin/clients", methods=["GET"])
@login_required(api=True, role="admin")
def get_admin_clients():

    try:
        clients = DashboardController.get_all_clients()

        return jsonify({
            "success": True,
            "clients": clients
        }), 200

    except pymysql.MySQLError:
        current_app.logger.exception(
            "Admin client management query failed."
        )

        return jsonify({
            "success": False,
            "message": "Unable to load clients."
        }), 500


@dashboard_api_bp.route("/admin/clients/<int:user_id>", methods=["GET"])
@login_required(api=True, role="admin")
def get_admin_client_details(user_id):

    try:
        client = DashboardController.get_client_details(user_id)

        if not client:
            return jsonify({
                "success": False,
                "message": "Client not found."
            }), 404

        return jsonify({
            "success": True,
            "client": client
        }), 200

    except pymysql.MySQLError:
        current_app.logger.exception(
            "Admin client details query failed."
        )

        return jsonify({
            "success": False,
            "message": "Unable to load client details."
        }), 500


