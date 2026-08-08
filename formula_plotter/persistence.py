import json
from pathlib import Path

from .models import Project


class ProjectStore:
    @staticmethod
    def save(project: Project, path: str | Path) -> None:
        Path(path).write_text(json.dumps(project.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")

    @staticmethod
    def load(path: str | Path) -> Project:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("プロジェクトファイルの形式が不正です")
        return Project.from_dict(data)
