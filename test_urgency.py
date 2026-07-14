from app.services.urgency_engine import calculate_urgency


test_cases = [
    {
        "subject": "Production completely unavailable",
        "body": "All users are blocked and receiving 500 errors.",
    },
    {
        "subject": "Dashboard is slow",
        "body": "Analytics pages have high latency sometimes.",
    },
    {
        "subject": "How do I export reports?",
        "body": "Can you explain how report exports work?",
    },
]


for ticket in test_cases:
    result = calculate_urgency(
        ticket["subject"],
        ticket["body"],
    )

    print("\n------------------------")
    print("Subject:", ticket["subject"])
    print("Result:", result)