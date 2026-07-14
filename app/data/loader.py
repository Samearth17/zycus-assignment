import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge-base"


def load_tickets():
    with open(DATA_DIR / "tickets.json", "r", encoding="utf-8") as file:
        return json.load(file)


def load_accounts():
    with open(DATA_DIR / "accounts.json", "r", encoding="utf-8") as file:
        return json.load(file)


def load_knowledge_base():
    documents = []

    for file_path in KNOWLEDGE_BASE_DIR.rglob("*.md"):
        with open(file_path, "r", encoding="utf-8") as file:
            documents.append(
                {
                    "title": file_path.stem,
                    "path": str(file_path.relative_to(KNOWLEDGE_BASE_DIR)),
                    "content": file.read(),
                }
            )

    return documents