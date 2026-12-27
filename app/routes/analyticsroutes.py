
from flask import Blueprint, jsonify, session, request, current_app
import pymysql

from app.controllers.analyticscontroller import AnalyticsController


analytics_bp = Blueprint(
    "analytics",
    __name__,
    url_prefix="/api/analytics"
)


@analytics_bp.route("/", methods=["GET"])
def get_analytics():

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "success": False,
            "message": "Please log in to access analytics."
        }), 401

    period = request.args.get("period", "30days")

    allowed_periods = [
        "today",
        "7days",
        "30days",
        "month"
    ]

    if period not in allowed_periods:
        return jsonify({
            "success": False,
            "message": "Invalid analytics date filter."
        }), 400

    try:
        analytics = AnalyticsController.get_analytics(
            user_id,
            period
        )

        if analytics is None:
            return jsonify({
                "success": False,
                "message": "No workspace was found or the selected period is invalid."
            }), 404

        return jsonify({
            "success": True,
            "analytics": analytics
        }), 200

    except pymysql.MySQLError:
        current_app.logger.exception(
            "Analytics database query failed."
        )

        return jsonify({
            "success": False,
            "message": "Unable to load analytics."
        }), 500

    except Exception:
        current_app.logger.exception(
            "Unexpected analytics error."
        )

        return jsonify({
            "success": False,
            "message": "An unexpected error occurred."
        }), 500
