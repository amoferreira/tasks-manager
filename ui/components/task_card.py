from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from models.task import Task, TaskStatus
from ui import theme


class TaskCard(ctk.CTkFrame):
    def __init__(
        self,
        parent: ctk.CTkScrollableFrame,
        task: Task,
        on_edit: Callable[[Task], None],
        on_delete: Callable[[Task], None],
        on_done: Callable[[Task], None],
    ) -> None:
        super().__init__(parent, corner_radius=theme.CARD_CORNER_RADIUS)
        self._task = task
        self._on_edit = on_edit
        self._on_delete = on_delete
        self._on_done = on_done

        self.grid_columnconfigure(1, weight=1)
        self._build()

    def _build(self) -> None:
        task = self._task
        priority_colour = theme.PRIORITY_COLOURS.get(task.priority, "#95a5a6")

        # ── Left priority bar ──────────────────────────────────────────
        bar = ctk.CTkFrame(self, width=6, corner_radius=0, fg_color=priority_colour)
        bar.grid(row=0, column=0, rowspan=3, sticky="ns", padx=(0, 10))
        bar.grid_propagate(False)

        # ── Title ──────────────────────────────────────────────────────
        ctk.CTkLabel(
            self,
            text=task.title,
            font=ctk.CTkFont(size=theme.FONT_SIZE_BODY, weight="bold"),
            anchor="w",
        ).grid(row=0, column=1, sticky="ew", padx=(0, theme.PADDING), pady=(theme.PADDING, 2))

        # ── Description (truncated) ────────────────────────────────────
        if task.description:
            desc = task.description[:140] + ("…" if len(task.description) > 140 else "")
            ctk.CTkLabel(
                self,
                text=desc,
                font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                text_color=("gray40", "gray65"),
                anchor="w",
                wraplength=540,
                justify="left",
            ).grid(row=1, column=1, sticky="ew", padx=(0, theme.PADDING), pady=(0, 4))

        # ── Meta row: status badge, priority, tags, due date ───────────
        meta = ctk.CTkFrame(self, fg_color="transparent")
        meta.grid(row=2, column=1, sticky="ew", padx=(0, theme.PADDING), pady=(0, theme.PADDING))

        status_colour = theme.STATUS_COLOURS.get(task.status.value, "#95a5a6")
        ctk.CTkLabel(
            meta,
            text=theme.STATUS_LABELS.get(task.status.value, task.status.value),
            fg_color=status_colour,
            corner_radius=4,
            text_color="white",
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
            padx=8,
            pady=1,
        ).grid(row=0, column=0, padx=(0, 8))

        ctk.CTkLabel(
            meta,
            text=f"● {theme.PRIORITY_LABELS.get(task.priority, str(task.priority))}",
            text_color=priority_colour,
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
        ).grid(row=0, column=1, padx=(0, 8))

        col = 2
        if task.tags:
            ctk.CTkLabel(
                meta,
                text="  ".join(f"#{t}" for t in task.tags[:4]),
                font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                text_color=("gray45", "gray65"),
            ).grid(row=0, column=col, padx=(0, 8))
            col += 1

        if task.due_date:
            ctk.CTkLabel(
                meta,
                text=f"Due {task.due_date.strftime('%Y-%m-%d')}",
                font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                text_color=("gray45", "gray65"),
            ).grid(row=0, column=col)

        # ── Action buttons ─────────────────────────────────────────────
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=0, column=2, rowspan=3, padx=theme.PADDING, pady=theme.PADDING, sticky="ns")

        if task.status != TaskStatus.DONE:
            ctk.CTkButton(
                actions,
                text="✓ Done",
                width=76,
                height=28,
                fg_color="#2ecc71",
                hover_color="#27ae60",
                command=lambda: self._on_done(self._task),
            ).pack(pady=(0, 4))

        ctk.CTkButton(
            actions,
            text="Edit",
            width=76,
            height=28,
            fg_color="transparent",
            border_width=1,
            command=lambda: self._on_edit(self._task),
        ).pack(pady=(0, 4))

        ctk.CTkButton(
            actions,
            text="Delete",
            width=76,
            height=28,
            fg_color="transparent",
            text_color="#e74c3c",
            border_color="#e74c3c",
            border_width=1,
            hover_color=("gray88", "gray18"),
            command=self._confirm_delete,
        ).pack()

    # ------------------------------------------------------------------

    def _confirm_delete(self) -> None:
        dlg = ctk.CTkToplevel(self)
        dlg.title("Confirm Delete")
        dlg.geometry("340x140")
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.focus()

        ctk.CTkLabel(
            dlg,
            text=f'Delete task "{self._task.title}"?',
            wraplength=300,
        ).pack(pady=20)

        row = ctk.CTkFrame(dlg, fg_color="transparent")
        row.pack()

        ctk.CTkButton(
            row, text="Cancel", fg_color="transparent", border_width=1,
            command=dlg.destroy,
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            row, text="Delete", fg_color="#e74c3c", hover_color="#c0392b",
            command=lambda: (dlg.destroy(), self._on_delete(self._task)),
        ).pack(side="left")
