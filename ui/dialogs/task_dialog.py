from __future__ import annotations

from datetime import datetime
from typing import Callable

import customtkinter as ctk

from models.task import Task, TaskStatus
from storage.task_repo import TaskRepository
from ui import theme

_STATUS_TO_LABEL: dict[TaskStatus, str] = {
    TaskStatus.TODO: "To Do",
    TaskStatus.IN_PROGRESS: "In Progress",
    TaskStatus.DONE: "Done",
}
_LABEL_TO_STATUS: dict[str, TaskStatus] = {v: k for k, v in _STATUS_TO_LABEL.items()}

_PRIORITY_TO_LABEL: dict[int, str] = {1: "High", 2: "Medium", 3: "Low"}
_LABEL_TO_PRIORITY: dict[str, int] = {v: k for k, v in _PRIORITY_TO_LABEL.items()}


class TaskDialog(ctk.CTkToplevel):
    def __init__(
        self,
        parent: ctk.CTkFrame,
        repo: TaskRepository,
        task: Task | None,
        on_save: Callable[[], None],
    ) -> None:
        super().__init__(parent)
        self._repo = repo
        self._task = task
        self._on_save = on_save

        self.title("Edit Task" if task else "New Task")
        self.geometry("500x540")
        self.resizable(False, False)
        self.grab_set()
        self.focus()
        self.bind("<Escape>", lambda _: self.destroy())

        self._build()
        if task:
            self._populate(task)

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        p = theme.PADDING
        row = 0

        # Title
        ctk.CTkLabel(self, text="Title *", anchor="w").grid(
            row=row, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        row += 1
        self._title_entry = ctk.CTkEntry(self, placeholder_text="Task title")
        self._title_entry.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Description
        ctk.CTkLabel(self, text="Description", anchor="w").grid(
            row=row, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        row += 1
        self._desc_box = ctk.CTkTextbox(self, height=90)
        self._desc_box.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Status + Priority (side by side)
        sp = ctk.CTkFrame(self, fg_color="transparent")
        sp.grid(row=row, column=0, sticky="ew", padx=p, pady=(p, 0))
        sp.grid_columnconfigure((0, 1), weight=1)
        row += 1

        ctk.CTkLabel(sp, text="Status", anchor="w").grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(sp, text="Priority", anchor="w").grid(
            row=0, column=1, sticky="ew", padx=(p, 0)
        )

        self._status_var = ctk.StringVar(value="To Do")
        ctk.CTkOptionMenu(
            sp,
            variable=self._status_var,
            values=list(_LABEL_TO_STATUS.keys()),
        ).grid(row=1, column=0, sticky="ew", pady=(2, 0))

        self._priority_var = ctk.StringVar(value="Medium")
        ctk.CTkOptionMenu(
            sp,
            variable=self._priority_var,
            values=list(_LABEL_TO_PRIORITY.keys()),
        ).grid(row=1, column=1, sticky="ew", padx=(p, 0), pady=(2, 0))

        # Tags
        ctk.CTkLabel(self, text="Tags (comma-separated)", anchor="w").grid(
            row=row, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        row += 1
        self._tags_entry = ctk.CTkEntry(self, placeholder_text="e.g. backend, urgent")
        self._tags_entry.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Due date
        ctk.CTkLabel(self, text="Due Date (YYYY-MM-DD, optional)", anchor="w").grid(
            row=row, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        row += 1
        self._due_entry = ctk.CTkEntry(self, placeholder_text="2026-12-31")
        self._due_entry.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Inline error
        self._error_label = ctk.CTkLabel(
            self, text="", text_color="#e74c3c", anchor="w",
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
        )
        self._error_label.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Buttons
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.grid(row=row, column=0, pady=p)
        ctk.CTkButton(
            btns, text="Cancel", fg_color="transparent", border_width=1,
            command=self.destroy,
        ).pack(side="left", padx=8)
        ctk.CTkButton(btns, text="Save", command=self._save).pack(side="left")

    def _populate(self, task: Task) -> None:
        self._title_entry.insert(0, task.title)
        self._desc_box.insert("1.0", task.description)
        self._status_var.set(_STATUS_TO_LABEL.get(task.status, "To Do"))
        self._priority_var.set(_PRIORITY_TO_LABEL.get(task.priority, "Medium"))
        self._tags_entry.insert(0, ", ".join(task.tags))
        if task.due_date:
            self._due_entry.insert(0, task.due_date.strftime("%Y-%m-%d"))

    # ------------------------------------------------------------------
    # Save
    # ------------------------------------------------------------------

    def _save(self) -> None:
        title = self._title_entry.get().strip()
        if not title:
            self._error_label.configure(text="Title is required.")
            return

        description = self._desc_box.get("1.0", "end-1c").strip()
        status = _LABEL_TO_STATUS[self._status_var.get()]
        priority = _LABEL_TO_PRIORITY[self._priority_var.get()]

        raw_tags = self._tags_entry.get().strip()
        tags = [t.strip() for t in raw_tags.split(",") if t.strip()] if raw_tags else []

        due_date: datetime | None = None
        raw_due = self._due_entry.get().strip()
        if raw_due:
            try:
                due_date = datetime.strptime(raw_due, "%Y-%m-%d")
            except ValueError:
                self._error_label.configure(text="Due date must be YYYY-MM-DD.")
                return

        if self._task is None:
            self._repo.add(
                Task(
                    title=title,
                    description=description,
                    status=status,
                    priority=priority,
                    tags=tags,
                    due_date=due_date,
                )
            )
        else:
            self._task.title = title
            self._task.description = description
            self._task.status = status
            self._task.priority = priority
            self._task.tags = tags
            self._task.due_date = due_date
            self._repo.update(self._task)

        self._on_save()
        self.destroy()
