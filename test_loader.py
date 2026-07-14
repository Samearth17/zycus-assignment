from app.data.loader import (
    load_tickets,
    load_accounts,
    load_knowledge_base,
)


tickets = load_tickets()
accounts = load_accounts()
knowledge_base = load_knowledge_base()


print("Tickets:", len(tickets))
print("Accounts:", len(accounts))
print("KB Documents:", len(knowledge_base))

print("\nSample Ticket:")
print(tickets[0])

print("\nSample Account:")
print(accounts[0])

print("\nKB Documents:")
for document in knowledge_base:
    print(document["path"])