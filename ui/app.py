from __future__ import annotations

import customtkinter as ctk

from storage.db import get_db
from storage.task_repo import TaskRepository
from storage.ticket_repo import TicketRepository
from ui import theme
from ui.task_view import TaskView
from ui.ticket_view import TicketView


class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Task & Ticket Manager")
        self.geometry("1200x720")
        self.minsize(theme.WINDOW_MIN_WIDTH, theme.WINDOW_MIN_HEIGHT)

        # Repositories
        self._db = get_db()
        self.task_repo = TaskRepository(self._db)
        self.ticket_repo = TicketRepository(self._db)

        self._build_layout()
        self._bind_shortcuts()
        self._current_view = "tasks"
        self._show_view("tasks")

        self.protocol("WM_DELETE_WINDOW", self.destroy)

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build_layout(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self._sidebar = ctk.CTkFrame(self, width=theme.SIDEBAR_WIDTH, corner_radius=0)
        self._sidebar.grid(row=0, column=0, sticky="nsew")
        self._sidebar.grid_propagate(False)
        self._build_sidebar()

        # Content area
        self._content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self._content.grid(row=0, column=1, sticky="nsew")
        self._content.grid_columnconfigure(0, weight=1)
        self._content.grid_rowconfigure(0, weight=1)

        # Instantiate views (hidden until navigated to)
        self._task_view = TaskView(self._content, self.task_repo)
        self._ticket_view = TicketView(self._content, self.ticket_repo)

    def _build_sidebar(self) -> None:
        self._sidebar.grid_columnconfigure(0, weight=1)
        self._sidebar.grid_rowconfigure(10, weight=1)  # push bottom widget down

        # App title
        ctk.CTkLabel(
            self._sidebar,
            text="Task Manager",
            font=ctk.CTkFont(size=theme.FONT_SIZE_TITLE, weight="bold"),
        ).grid(row=0, column=0, padx=theme.PADDING, pady=(24, 28), sticky="ew")

        # Navigation buttons
        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        nav_items = [("tasks", "📋  Tasks"), ("tickets", "🎫  Tickets")]
        for i, (key, label) in enumerate(nav_items, start=1):
            btn = ctk.CTkButton(
                self._sidebar,
                text=label,
                anchor="w",
                fg_color="transparent",
                hover_color=("gray70", "gray30"),
                command=lambda k=key: self._show_view(k),
            )
            btn.grid(row=i, column=0, padx=theme.PADDING, pady=4, sticky="ew")
            self._nav_buttons[key] = btn

        # Dark / light mode toggle
        self._appearance_switch = ctk.CTkSwitch(
            self._sidebar,
            text="Dark Mode",
            command=self._toggle_appearance,
        )
        self._appearance_switch.select()  # dark is the default
        self._appearance_switch.grid(
            row=11, column=0, padx=theme.PADDING, pady=20, sticky="sw"
        )

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def _show_view(self, view_name: str) -> None:
        self._task_view.grid_forget()
        self._ticket_view.grid_forget()

        for key, btn in self._nav_buttons.items():
            btn.configure(
                fg_color=("gray75", "gray25") if key == view_name else "transparent"
            )

        match view_name:
            case "tasks":
                self._task_view.grid(row=0, column=0, sticky="nsew")
                self._task_view.refresh()
            case "tickets":
                self._ticket_view.grid(row=0, column=0, sticky="nsew")
                self._ticket_view.refresh()

        self._current_view = view_name

    # ------------------------------------------------------------------
    # Appearance
    # ------------------------------------------------------------------

    def _toggle_appearance(self) -> None:
        new_mode = "dark" if self._appearance_switch.get() else "light"
        ctk.set_appearance_mode(new_mode)
        self._appearance_switch.configure(
            text="Dark Mode" if new_mode == "dark" else "Light Mode"
        )

    # ------------------------------------------------------------------
    # Keyboard shortcuts
    # ------------------------------------------------------------------

    def _bind_shortcuts(self) -> None:
        self.bind("<Control-n>", self._on_new)

    def _on_new(self, _event=None) -> None:
        match self._current_view:
            case "tasks":
                self._task_view.open_new_dialog()
            case "tickets":
                self._ticket_view.open_new_dialog()

    # ------------------------------------------------------------------
    # Cleanup
    # ------------------------------------------------------------------

    def destroy(self) -> None:
        self._db.close()
        super().destroy()
