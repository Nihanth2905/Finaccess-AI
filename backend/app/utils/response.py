from typing import Any


def success_response(data: Any) -> dict[str, Any]:
    return {"ok": True, "data": data}
