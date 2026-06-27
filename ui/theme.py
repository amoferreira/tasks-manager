from __future__ import annotations

# ---------------------------------------------------------------------------
# Fonts
# ---------------------------------------------------------------------------
FONT_FAMILY = "Roboto"
FONT_SIZE_TITLE = 22
FONT_SIZE_SUBTITLE = 19
FONT_SIZE_BODY = 17
FONT_SIZE_SMALL = 15

# ---------------------------------------------------------------------------
# Priority  (1 = high, 2 = medium, 3 = low)
# ---------------------------------------------------------------------------
PRIORITY_COLOURS: dict[int, str] = {
    1: "#e74c3c",
    2: "#f39c12",
    3: "#2ecc71",
}

PRIORITY_LABELS: dict[int, str] = {
    1: "High",
    2: "Medium",
    3: "Low",
}

# ---------------------------------------------------------------------------
# Status badge colours
# ---------------------------------------------------------------------------
STATUS_COLOURS: dict[str, str] = {
    # task statuses
    "todo": "#95a5a6",
    "in_progress": "#3498db",
    "done": "#2ecc71",
    # ticket statuses
    "pending": "#95a5a6",
    "analysed": "#3498db",
    "resolved": "#2ecc71",
    "escalated": "#e74c3c",
}

STATUS_LABELS: dict[str, str] = {
    "todo": "To Do",
    "in_progress": "In Progress",
    "done": "Done",
    "pending": "Pending",
    "analysed": "Analysed",
    "resolved": "Resolved",
    "escalated": "Escalated",
}

# Ticket type colours
TICKET_TYPE_COLOURS: dict[str, str] = {
    "bug": "#e74c3c",
    "feature": "#3498db",
    "support": "#f39c12",
    "other": "#95a5a6",
}

# ---------------------------------------------------------------------------
# Geometry & spacing
# ---------------------------------------------------------------------------
PADDING = 10
CARD_CORNER_RADIUS = 8
SIDEBAR_WIDTH = 170
WINDOW_MIN_WIDTH = 900
WINDOW_MIN_HEIGHT = 600
