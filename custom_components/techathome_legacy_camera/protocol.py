"""Parse the text-only Netwave CGI protocol without evaluating JavaScript."""
import re

_ASSIGNMENT = re.compile(r"^\s*var\s+([A-Za-z_]\w*)\s*=\s*(?:'([^'\r\n]*)'|(-?\d+))\s*;\s*$", re.MULTILINE)

def parse_vars(body: str) -> dict:
    data = {}
    for match in _ASSIGNMENT.finditer(body):
        key, quoted, number = match.groups()
        data[key] = int(number) if number is not None else quoted
    return data

def parse_status(body: str) -> dict:
    data = parse_vars(body)
    if not isinstance(data.get("id"), str) or not data["id"] or not isinstance(data.get("alarm_status"), int):
        raise ValueError("Invalid Netwave status")
    return data

def parse_picture(body: str) -> dict:
    data = parse_vars(body)
    if not all(isinstance(data.get(key), int) for key in ("resolution", "brightness", "contrast", "flip")):
        raise ValueError("Invalid picture parameters")
    return data
