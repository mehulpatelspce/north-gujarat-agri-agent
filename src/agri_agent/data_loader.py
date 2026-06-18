import json
from pathlib import Path
from typing import List, Dict


def load_local_knowledge(path: str) -> List[Dict[str, str]]:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Knowledge file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)
