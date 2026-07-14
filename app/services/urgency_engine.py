URGENCY_SIGNALS = {
    "critical": {
        "keywords": [
            "production down",
            "production unavailable",
            "data loss",
            "security breach",
            "all users",
            "entire company",
            "completely unavailable",
            "business stopped",
            "outage",
        ],
        "weight": 4,
    },
    "high": {
        "keywords": [
            "blocked",
            "cannot login",
            "can't login",
            "500 error",
            "failing",
            "urgent",
            "sla",
            "critical",
            "unavailable",
        ],
        "weight": 2,
    },
    "medium": {
        "keywords": [
            "intermittent",
            "slow",
            "latency",
            "degraded",
            "sometimes",
            "degradation",
        ],
        "weight": 1,
    },
}


def calculate_urgency(subject: str, body: str):
    ticket_text = f"{subject} {body}".lower()

    score = 0
    matched_signals = []

    for signal_group in URGENCY_SIGNALS.values():
        for keyword in signal_group["keywords"]:
            if keyword in ticket_text:
                score += signal_group["weight"]
                matched_signals.append(keyword)

    if score >= 6:
        urgency = "P1"
    elif score >= 4:
        urgency = "P2"
    elif score >= 2:
        urgency = "P3"
    else:
        urgency = "P4"

    return {
        "urgency": urgency,
        "score": score,
        "matched_signals": matched_signals,
    }