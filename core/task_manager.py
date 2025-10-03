"""Task management module for Forge Ops."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from uuid import uuid4


def _utcnow_iso() -> str:
    """Return the current UTC time in ISO 8601 format."""
    return datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class TaskComment:
    comment: str
    timestamp: str = field(default_factory=_utcnow_iso)

    def to_dict(self) -> Dict[str, str]:
        return {
            "comment": self.comment,
            "timestamp": self.timestamp,
        }


@dataclass
class Task:
    subject: str
    description: str
    status: str
    priority: str
    task_id: str = field(default_factory=lambda: str(uuid4()))
    date_created: str = field(default_factory=_utcnow_iso)
    comments: List[TaskComment] = field(default_factory=list)

    def add_comment(self, comment: str) -> None:
        self.comments.append(TaskComment(comment=comment))

    def to_dict(self) -> Dict[str, object]:
        return {
            "task_id": self.task_id,
            "subject": self.subject,
            "description": self.description,
            "status": self.status,
            "date_created": self.date_created,
            "priority": self.priority,
            "comments": [comment.to_dict() for comment in self.comments],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "Task":
        comments = [TaskComment(**comment) for comment in data.get("comments", [])]
        return cls(
            task_id=data.get("task_id", str(uuid4())),
            subject=data.get("subject", ""),
            description=data.get("description", ""),
            status=data.get("status", ""),
            date_created=data.get("date_created", _utcnow_iso()),
            priority=data.get("priority", ""),
            comments=comments,
        )


class TaskManager:
    """Manage lifecycle of task lists and their tasks."""

    DEFAULT_VERSION = "1.0"

    def __init__(
        self,
        list_name: str,
        *,
        created_by: str,
        association: Optional[str] = None,
        storage_dir: str = "tasks",
    ) -> None:
        self.list_name = list_name
        self.created_by = created_by
        self.association = association
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        self.file_path = self.storage_dir / f"{self._normalized_name}.json"
        self._data: Dict[str, object] = {}
        self._tasks: Dict[str, Task] = {}
        self._load_or_initialize()

    @property
    def _normalized_name(self) -> str:
        return self.list_name.lower().replace(" ", "_")

    def _load_or_initialize(self) -> None:
        if self.file_path.exists():
            self._load()
        else:
            self._initialize()
            self._save()

    def _initialize(self) -> None:
        created_on = _utcnow_iso()
        self._data = {
            "name": self.list_name,
            "created_by": self.created_by,
            "created_on": created_on,
            "association": self.association,
            "version": self.DEFAULT_VERSION,
            "tasks": [],
        }
        self._tasks = {}

    def _load(self) -> None:
        try:
            with self.file_path.open("r", encoding="utf-8") as handle:
                stored = json.load(handle)
        except (json.JSONDecodeError, OSError) as exc:
            raise RuntimeError(f"Unable to load task list: {exc}") from exc

        self._data = {
            "name": stored.get("name", self.list_name),
            "created_by": stored.get("created_by", self.created_by),
            "created_on": stored.get("created_on", _utcnow_iso()),
            "association": stored.get("association"),
            "version": stored.get("version", self.DEFAULT_VERSION),
            "tasks": stored.get("tasks", []),
        }
        self.list_name = str(self._data["name"])
        self.created_by = str(self._data["created_by"])
        self.association = self._data.get("association")
        self._tasks = {
            task_data["task_id"]: Task.from_dict(task_data)
            for task_data in self._data["tasks"]
        }

    def _save(self) -> None:
        payload = dict(self._data)
        payload["tasks"] = [task.to_dict() for task in self._tasks.values()]
        self._data["tasks"] = payload["tasks"]
        try:
            with self.file_path.open("w", encoding="utf-8") as handle:
                json.dump(payload, handle, indent=2)
        except OSError as exc:
            raise RuntimeError(f"Unable to save task list: {exc}") from exc

    # Public API

    @property
    def version(self) -> str:
        return str(self._data.get("version", self.DEFAULT_VERSION))

    def bump_version(self, version: Optional[str] = None, *, save: bool = True) -> None:
        if version is not None:
            self._data["version"] = version
        else:
            major, _, minor = self.version.partition(".")
            try:
                next_minor = int(minor or 0) + 1
            except ValueError:
                next_minor = 1
            self._data["version"] = f"{major or 1}.{next_minor}"
        if save:
            self._save()

    def list_tasks(self) -> List[Task]:
        return list(self._tasks.values())

    def get_task(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)

    def add_task(
        self,
        *,
        subject: str,
        description: str,
        status: str,
        priority: str,
    ) -> Task:
        task = Task(
            subject=subject,
            description=description,
            status=status,
            priority=priority,
        )
        self._tasks[task.task_id] = task
        self.bump_version(save=False)
        self._save()
        return task

    def update_task(self, task_id: str, **updates: str) -> Task:
        task = self._tasks.get(task_id)
        if not task:
            raise KeyError(f"Task '{task_id}' does not exist")

        for field_name in ("subject", "description", "status", "priority"):
            if field_name in updates and updates[field_name] is not None:
                setattr(task, field_name, updates[field_name])
        self.bump_version(save=False)
        self._save()
        return task

    def remove_task(self, task_id: str) -> None:
        if task_id not in self._tasks:
            raise KeyError(f"Task '{task_id}' does not exist")
        del self._tasks[task_id]
        self.bump_version(save=False)
        self._save()

    def add_comment(self, task_id: str, comment: str) -> TaskComment:
        task = self._tasks.get(task_id)
        if not task:
            raise KeyError(f"Task '{task_id}' does not exist")
        task.add_comment(comment)
        self.bump_version(save=False)
        self._save()
        return task.comments[-1]

    def metadata(self) -> Dict[str, object]:
        return {
            "name": self._data.get("name"),
            "created_by": self._data.get("created_by"),
            "created_on": self._data.get("created_on"),
            "association": self._data.get("association"),
            "version": self.version,
            "task_count": len(self._tasks),
        }
