import json
from typing import Any, Dict


def parse_json_response(text: str) -> Dict[str, Any]:
    return json.loads(text)
