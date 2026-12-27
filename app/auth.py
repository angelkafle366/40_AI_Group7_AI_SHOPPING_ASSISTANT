from functools import wraps

from flask import jsonify, redirect, session


def login_required(api=False):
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

            return view(*args, **kwargs)

        return wrapped

    return decorator
