from typing import Any, Optional


def success_response(
    data: Any,
    message: Optional[str] = None
):
    return {
        "success": True,
        "data": data,
        "message": message
    }


def error_response(
    message: str,
    data: Any = None
):
    return {
        "success": False,
        "data": data,
        "message": message
    }
