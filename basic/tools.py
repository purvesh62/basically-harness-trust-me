from browser import Session


def make_tools(s: Session):
    return {"browser_navigate": s.navigate, "browser_get_text": lambda: s.get_text(),
            "browser_fill": s.fill, "browser_click": s.click, "browser_query": s.query}


def schema(name, desc, *params):  # every param is a required string - keeps this tiny
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": {p: {"type": "string"} for p in params}, "required": list(params)}}}


SCHEMAS = [
    schema("browser_navigate", "Navigate to a URL.", "url"),
    schema("browser_get_text", "Get visible text of the current page."),
    schema("browser_fill", "Fill an input field.", "selector", "value"),
    schema("browser_click", "Click an element by CSS selector.", "selector"),
    schema("browser_query", "Get the text of the first element matching a CSS selector.", "selector"),
]
