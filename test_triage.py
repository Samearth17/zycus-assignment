from app.services.triage_service import TriageService


service = TriageService()

result = service.triage(
    subject="Production SSO completely unavailable",
    body=(
        "All users across our company are blocked "
        "from logging in through SSO. "
        "This is affecting production."
    ),
)


print("\nTRIAGE RESULT")
print("------------------------")

for key, value in result.items():
    print(f"{key}: {value}")