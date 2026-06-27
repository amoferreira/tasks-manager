from __future__ import annotations

from datetime import datetime

from tinydb import Query, TinyDB

from models.task import Task, TaskStatus


class TaskRepository:
    def __init__(self, db: TinyDB) -> None:
        self._table = db.table("tasks")

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def add(self, task: Task) -> Task:
        data = task.model_dump(mode="json")
        doc_id = self._table.insert(data)
        self._table.update({"id": doc_id}, doc_ids=[doc_id])
        task.id = doc_id
        return task

    def update(self, task: Task) -> Task | None:
        if task.id is None:
            return None
        task.updated_at = datetime.now()
        self._table.update(task.model_dump(mode="json"), doc_ids=[task.id])
        return task

    def delete(self, task_id: int) -> bool:
        if self._table.get(doc_id=task_id) is None:
            return False
        self._table.remove(doc_ids=[task_id])
        return True

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def get(self, task_id: int) -> Task | None:
        doc = self._table.get(doc_id=task_id)
        return Task.model_validate(dict(doc)) if doc is not None else None

    def get_all(self) -> list[Task]:
        return [Task.model_validate(dict(doc)) for doc in self._table.all()]

    def get_by_status(self, status: TaskStatus) -> list[Task]:
        q = Query()
        return [
            Task.model_validate(dict(doc))
            for doc in self._table.search(q.status == status.value)
        ]

    def search(self, query: str) -> list[Task]:
        lower = query.lower()
        return [
            Task.model_validate(dict(doc))
            for doc in self._table.all()
            if lower in doc.get("title", "").lower()
            or any(lower in tag.lower() for tag in doc.get("tags", []))
        ]
