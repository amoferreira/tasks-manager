from __future__ import annotations

import tkinter.messagebox as messagebox
from datetime import date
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
        self._tag_filters: set[str] = set()  # empty = all tags
        self._due_today: bool = False
        self._search_query: str = ""
        self._sort_mode: str = "default"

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
        search_row = ctk.CTkFrame(toolbar, corner_radius=0, fg_color="transparent")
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
        filter_row = ctk.CTkFrame(toolbar, corner_radius=0, fg_color="transparent")
        filter_row.grid(row=1, column=0, sticky="w", pady=(2, 2))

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

        # Separator + Due Today toggle
        ctk.CTkFrame(filter_row, width=1, fg_color=("gray70", "gray40")).grid(
            row=0, column=len(filters), padx=(8, 8), sticky="ns"
        )

        self._due_today_btn = ctk.CTkButton(
            filter_row,
            text="📅 Due Today",
            width=110,
            height=28,
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
            fg_color="transparent",
            hover_color=("gray65", "gray35"),
            command=self._toggle_due_today,
        )
        self._due_today_btn.grid(row=0, column=len(filters) + 1, padx=(0, 4))

        # Sort separator + dropdown
        ctk.CTkFrame(filter_row, width=1, fg_color=("gray70", "gray40")).grid(
            row=0, column=len(filters) + 2, padx=(8, 8), sticky="ns"
        )
        ctk.CTkLabel(
            filter_row,
            text="Sort:",
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
        ).grid(row=0, column=len(filters) + 3, padx=(0, 4))
        self._sort_var = ctk.StringVar(value="Default")
        ctk.CTkOptionMenu(
            filter_row,
            variable=self._sort_var,
            values=["Default", "Priority ↑", "Priority ↓", "Date ↑", "Date ↓", "Due Date"],
            width=120,
            height=28,
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
            command=self._on_sort_changed,
        ).grid(row=0, column=len(filters) + 4, padx=(0, 4))

        # ── Row 2: tag filter (rebuilt dynamically on each refresh) ──────
        self._tag_row = ctk.CTkFrame(toolbar, corner_radius=0, fg_color="transparent")
        self._tag_row.grid(row=2, column=0, sticky="w", pady=(2, 0))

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

    def _toggle_due_today(self) -> None:
        self._due_today = not self._due_today
        self._due_today_btn.configure(
            fg_color="#f39c12" if self._due_today else "transparent",
            text_color="white" if self._due_today else ("gray10", "gray90"),
        )
        self.refresh()

    def _toggle_tag_filter(self, tag: str) -> None:
        if tag in self._tag_filters:
            self._tag_filters.discard(tag)
        else:
            self._tag_filters.add(tag)
        self.refresh()

    def _clear_tag_filters(self) -> None:
        self._tag_filters.clear()
        self.refresh()

    def _delete_tag(self, tag: str) -> None:
        if messagebox.askyesno("Delete Tag", f"Delete unused tag '#{tag}'?", parent=self):
            self._repo.delete_tag(tag)
            self._tag_filters.discard(tag)
            self.refresh()

    def _on_sort_changed(self, value: str) -> None:
        sort_map = {
            "Default": "default",
            "Priority ↑": "priority_asc",
            "Priority ↓": "priority_desc",
            "Date ↑": "date_asc",
            "Date ↓": "date_desc",
            "Due Date": "due_date",
        }
        self._sort_mode = sort_map.get(value, "default")
        self.refresh()

    def _rebuild_tag_buttons(self) -> None:
        for widget in self._tag_row.winfo_children():
            widget.destroy()

        all_tags = self._repo.get_all_tags_with_count()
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
            fg_color=("gray75", "gray25") if not self._tag_filters else "transparent",
            hover_color=("gray65", "gray35"),
            command=self._clear_tag_filters,
        ).grid(row=0, column=1, padx=(0, 4))

        col = 2
        for tag, count in all_tags:
            is_selected = tag in self._tag_filters
            ctk.CTkButton(
                self._tag_row,
                text=f"#{tag}",
                width=max(64, len(tag) * 9 + 20),
                height=24,
                font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                fg_color="#3498db" if is_selected else "transparent",
                hover_color=("gray65", "gray35"),
                command=lambda t=tag: self._toggle_tag_filter(t),
            ).grid(row=0, column=col, padx=(0, 2))
            col += 1
            if count == 0:
                ctk.CTkButton(
                    self._tag_row,
                    text="×",
                    width=22,
                    height=24,
                    font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                    fg_color="#e74c3c",
                    hover_color="#c0392b",
                    text_color="white",
                    command=lambda t=tag: self._delete_tag(t),
                ).grid(row=0, column=col, padx=(0, 4))
                col += 1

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

        if self._tag_filters:
            tasks = [t for t in tasks if any(tag in t.tags for tag in self._tag_filters)]

        if self._due_today:
            today = date.today()
            tasks = [
                t for t in tasks
                if t.due_date is not None and t.due_date.date() == today
            ]

        return tasks

    # ------------------------------------------------------------------
    # Refresh
    # ------------------------------------------------------------------

    def refresh(self) -> None:
        self._rebuild_tag_buttons()

        for widget in self._scroll_frame.winfo_children():
            widget.destroy()

        tasks = self._get_tasks()
        if self._sort_mode == "priority_asc":
            tasks.sort(key=lambda t: (t.priority, -t.created_at.timestamp()))
        elif self._sort_mode == "priority_desc":
            tasks.sort(key=lambda t: (-t.priority, -t.created_at.timestamp()))
        elif self._sort_mode == "date_asc":
            tasks.sort(key=lambda t: t.created_at.timestamp())
        elif self._sort_mode == "date_desc":
            tasks.sort(key=lambda t: -t.created_at.timestamp())
        elif self._sort_mode == "due_date":
            tasks.sort(key=lambda t: (t.due_date is None, t.due_date.timestamp() if t.due_date else 0))
        else:  # default: active first → priority → newest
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
