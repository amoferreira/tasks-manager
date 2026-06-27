from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from models.task import Task, TaskStatus
from storage.task_repo import TaskRepository
from ui import theme
from ui.components.task_card import TaskCard
from ui.dialogs.task_dialog import TaskDialog


class TaskView(ctk.CTkFrame):
    def __init__(self, parent: ctk.CTkFrame, repo: TaskRepository) -> None:
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self._repo = repo
        self._filter: TaskStatus | None = None  # None = all
        self._tag_filter: str | None = None
        self._search_query: str = ""

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_toolbar()
        self._build_list()

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def _build_toolbar(self) -> None:
        toolbar = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", padx=theme.PADDING, pady=(theme.PADDING, 0))
        toolbar.grid_columnconfigure(0, weight=1)

        # ── Row 0: search + new button ────────────────────────────────
        search_row = ctk.CTkFrame(toolbar, fg_color="transparent")
        search_row.grid(row=0, column=0, sticky="ew")
        search_row.grid_columnconfigure(0, weight=1)

        self._search_var = ctk.StringVar()
        self._search_var.trace_add("write", self._on_search_changed)

        ctk.CTkEntry(
            search_row,
            placeholder_text="Search tasks by title or tag…",
            textvariable=self._search_var,
        ).grid(row=0, column=0, sticky="ew", padx=(0, theme.PADDING))

        ctk.CTkButton(
            search_row,
            text="+ New Task",
            width=120,
            command=self.open_new_dialog,
        ).grid(row=0, column=1)

        # ── Row 1: filter buttons ─────────────────────────────────────
        filter_row = ctk.CTkFrame(toolbar, fg_color="transparent")
        filter_row.grid(row=1, column=0, sticky="w", pady=(8, 0))

        self._filter_buttons: dict[TaskStatus | None, ctk.CTkButton] = {}
        filters: list[tuple[TaskStatus | None, str]] = [
            (None, "All"),
            (TaskStatus.TODO, "To Do"),
            (TaskStatus.IN_PROGRESS, "In Progress"),
            (TaskStatus.DONE, "Done"),
        ]

        for i, (status, label) in enumerate(filters):
            btn = ctk.CTkButton(
                filter_row,
                text=label,
                width=100,
                height=28,
                font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                fg_color=("gray75", "gray25") if status is None else "transparent",
                hover_color=("gray65", "gray35"),
                command=lambda s=status: self._set_filter(s),
            )
            btn.grid(row=0, column=i, padx=(0, 4))
            self._filter_buttons[status] = btn

        # ── Row 2: tag filter (rebuilt dynamically on each refresh) ──────
        self._tag_row = ctk.CTkFrame(toolbar, fg_color="transparent")
        self._tag_row.grid(row=2, column=0, sticky="w", pady=(4, 0))

    def _build_list(self) -> None:
        self._scroll_frame = ctk.CTkScrollableFrame(
            self, corner_radius=0, fg_color="transparent"
        )
        self._scroll_frame.grid(
            row=1, column=0, sticky="nsew", padx=theme.PADDING, pady=theme.PADDING
        )
        self._scroll_frame.grid_columnconfigure(0, weight=1)

    # ------------------------------------------------------------------
    # Filtering & search
    # ------------------------------------------------------------------

    def _set_filter(self, status: TaskStatus | None) -> None:
        self._filter = status
        for s, btn in self._filter_buttons.items():
            btn.configure(fg_color=("gray75", "gray25") if s == status else "transparent")
        self.refresh()

    def _set_tag_filter(self, tag: str | None) -> None:
        self._tag_filter = tag
        self.refresh()

    def _rebuild_tag_buttons(self) -> None:
        for widget in self._tag_row.winfo_children():
            widget.destroy()

        all_tags = sorted({tag for task in self._repo.get_all() for tag in task.tags})
        if not all_tags:
            return

        ctk.CTkLabel(
            self._tag_row,
            text="Tags:",
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
            width=44,
            anchor="w",
        ).grid(row=0, column=0, padx=(0, 4))

        # Clear button
        ctk.CTkButton(
            self._tag_row,
            text="All tags",
            width=70,
            height=24,
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
            fg_color=("gray75", "gray25") if self._tag_filter is None else "transparent",
            hover_color=("gray65", "gray35"),
            command=lambda: self._set_tag_filter(None),
        ).grid(row=0, column=1, padx=(0, 4))

        for i, tag in enumerate(all_tags):
            ctk.CTkButton(
                self._tag_row,
                text=f"#{tag}",
                width=max(64, len(tag) * 9 + 20),
                height=24,
                font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                fg_color="#3498db" if tag == self._tag_filter else "transparent",
                hover_color=("gray65", "gray35"),
                command=lambda t=tag: self._set_tag_filter(t),
            ).grid(row=0, column=i + 2, padx=(0, 4))

    def _on_search_changed(self, *_args: object) -> None:
        self._search_query = self._search_var.get()
        self.refresh()

    def _get_tasks(self) -> list[Task]:
        if self._search_query.strip():
            tasks = self._repo.search(self._search_query.strip())
            if self._filter is not None:
                tasks = [t for t in tasks if t.status == self._filter]
        elif self._filter is not None:
            tasks = self._repo.get_by_status(self._filter)
        else:
            tasks = self._repo.get_all()

        if self._tag_filter is not None:
            tasks = [t for t in tasks if self._tag_filter in t.tags]

        return tasks

    # ------------------------------------------------------------------
    # Refresh
    # ------------------------------------------------------------------

    def refresh(self) -> None:
        self._rebuild_tag_buttons()

        for widget in self._scroll_frame.winfo_children():
            widget.destroy()

        tasks = self._get_tasks()
        # Sort: active first, then by priority (1=high), then newest first
        tasks.sort(key=lambda t: (t.status == TaskStatus.DONE, t.priority, -t.created_at.timestamp()))

        if not tasks:
            ctk.CTkLabel(
                self._scroll_frame,
                text="No tasks found.  Press Ctrl+N or click '+ New Task' to add one.",
                text_color=("gray50", "gray60"),
                font=ctk.CTkFont(size=theme.FONT_SIZE_BODY),
            ).grid(row=0, column=0, pady=60)
            return

        for i, task in enumerate(tasks):
            TaskCard(
                self._scroll_frame,
                task=task,
                on_edit=self._on_edit,
                on_delete=self._on_delete,
                on_done=self._on_done,
            ).grid(row=i, column=0, sticky="ew", pady=(0, 6))

    # ------------------------------------------------------------------
    # Dialog entry points
    # ------------------------------------------------------------------

    def open_new_dialog(self) -> None:
        TaskDialog(self, repo=self._repo, task=None, on_save=self.refresh)

    # ------------------------------------------------------------------
    # Callbacks from cards
    # ------------------------------------------------------------------

    def _on_edit(self, task: Task) -> None:
        TaskDialog(self, repo=self._repo, task=task, on_save=self.refresh)

    def _on_delete(self, task: Task) -> None:
        if task.id is not None:
            self._repo.delete(task.id)
            self.refresh()

    def _on_done(self, task: Task) -> None:
        task.status = TaskStatus.DONE
        self._repo.update(task)
        self.refresh()
