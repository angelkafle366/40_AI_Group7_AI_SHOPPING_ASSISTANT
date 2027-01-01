
from functools import wraps

from flask import jsonify, redirect, session


def login_required(api=False, role=None):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):

            if not session.get("user_id"):
                if api:
                    return jsonify({
                        "success": False,
                        "message": "Please log in first."
                    }), 401

                return redirect("/login")

            if role and session.get("role") != role:
                if api:
                    return jsonify({
                        "success": False,
                        "message": "You are not authorized to access this resource."
                    }), 403

                if session.get("role") == "admin":
                    return redirect("/admin/dashboard")

                return redirect("/dashboard")

            return view(*args, **kwargs)

        return wrapped

    return decorator
