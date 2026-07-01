from __future__ import annotations

from datetime import datetime

from tinydb import Query, TinyDB

from models.task import Task, TaskStatus


class TaskRepository:
    def __init__(self, db: TinyDB) -> None:
        self._table = db.table("tasks")
        self._tags_table = db.table("global_tags")
        self._migrate_existing_tags()

    # ------------------------------------------------------------------
    # Tag helpers
    # ------------------------------------------------------------------

    def _migrate_existing_tags(self) -> None:
        """Populate global_tags from existing tasks on first run."""
        if self._tags_table.all():
            return
        for doc in self._table.all():
            self._sync_tags(doc.get("tags", []))

    def _sync_tags(self, tags: list[str]) -> None:
        """Register new tags in the global tag store."""
        q = Query()
        for tag in tags:
            if not self._tags_table.search(q.name == tag):
                self._tags_table.insert({"name": tag})

    def get_all_tags_with_count(self) -> list[tuple[str, int]]:
        """Return all global tags with how many tasks currently use each."""
        task_tags: list[str] = []
        for doc in self._table.all():
            task_tags.extend(doc.get("tags", []))
        result = [(doc["name"], task_tags.count(doc["name"])) for doc in self._tags_table.all()]
        return sorted(result, key=lambda x: x[0])

    def delete_tag(self, tag: str) -> bool:
        """Delete a tag from the global store only if no task uses it."""
        in_use = any(tag in doc.get("tags", []) for doc in self._table.all())
        if in_use:
            return False
        q = Query()
        self._tags_table.remove(q.name == tag)
        return True

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def add(self, task: Task) -> Task:
        data = task.model_dump(mode="json")
        doc_id = self._table.insert(data)
        self._table.update({"id": doc_id}, doc_ids=[doc_id])
        task.id = doc_id
        self._sync_tags(task.tags)
        return task

    def update(self, task: Task) -> Task | None:
        if task.id is None:
            return None
        task.updated_at = datetime.now()
        self._table.update(task.model_dump(mode="json"), doc_ids=[task.id])
        self._sync_tags(task.tags)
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
