from __future__ import annotations

import customtkinter as ctk

from models.ticket import Ticket, TicketStatus, TicketType
from storage.ticket_repo import TicketRepository
from ui import theme
from ui.components.ticket_card import TicketCard
from ui.dialogs.ticket_dialog import TicketDialog


class TicketView(ctk.CTkFrame):
    def __init__(self, parent: ctk.CTkFrame, repo: TicketRepository) -> None:
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self._repo = repo
        self._status_filter: TicketStatus | None = None
        self._type_filter: TicketType | None = None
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
            placeholder_text="Search tickets by title, ref, or tag…",
            textvariable=self._search_var,
        ).grid(row=0, column=0, sticky="ew", padx=(0, theme.PADDING))

        ctk.CTkButton(
            search_row,
            text="+ New Ticket",
            width=130,
            command=self.open_new_dialog,
        ).grid(row=0, column=1)

        # ── Row 1: status filter ───────────────────────────────────────
        status_row = ctk.CTkFrame(toolbar, fg_color="transparent")
        status_row.grid(row=1, column=0, sticky="w", pady=(8, 0))

        ctk.CTkLabel(
            status_row,
            text="Status:",
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
            width=48,
            anchor="w",
        ).grid(row=0, column=0, padx=(0, 4))

        self._status_buttons: dict[TicketStatus | None, ctk.CTkButton] = {}
        status_filters: list[tuple[TicketStatus | None, str]] = [
            (None, "All"),
            (TicketStatus.PENDING, "Pending"),
            (TicketStatus.ANALYSED, "Analysed"),
            (TicketStatus.RESOLVED, "Resolved"),
            (TicketStatus.ESCALATED, "Escalated"),
        ]

        for i, (status, label) in enumerate(status_filters):
            btn = ctk.CTkButton(
                status_row,
                text=label,
                width=90,
                height=28,
                font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                fg_color=("gray75", "gray25") if status is None else "transparent",
                hover_color=("gray65", "gray35"),
                command=lambda s=status: self._set_status_filter(s),
            )
            btn.grid(row=0, column=i + 1, padx=(0, 4))
            self._status_buttons[status] = btn

        # ── Row 2: type filter ─────────────────────────────────────────
        type_row = ctk.CTkFrame(toolbar, fg_color="transparent")
        type_row.grid(row=2, column=0, sticky="w", pady=(4, 0))

        ctk.CTkLabel(
            type_row,
            text="Type:",
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
            width=48,
            anchor="w",
        ).grid(row=0, column=0, padx=(0, 4))

        self._type_buttons: dict[TicketType | None, ctk.CTkButton] = {}
        type_filters: list[tuple[TicketType | None, str]] = [
            (None, "All"),
            (TicketType.BUG, "Bug"),
            (TicketType.FEATURE, "Feature"),
            (TicketType.SUPPORT, "Support"),
            (TicketType.OTHER, "Other"),
        ]

        for i, (ttype, label) in enumerate(type_filters):
            btn = ctk.CTkButton(
                type_row,
                text=label,
                width=90,
                height=28,
                font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                fg_color=("gray75", "gray25") if ttype is None else "transparent",
                hover_color=("gray65", "gray35"),
                command=lambda t=ttype: self._set_type_filter(t),
            )
            btn.grid(row=0, column=i + 1, padx=(0, 4))
            self._type_buttons[ttype] = btn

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

    def _set_status_filter(self, status: TicketStatus | None) -> None:
        self._status_filter = status
        for s, btn in self._status_buttons.items():
            btn.configure(fg_color=("gray75", "gray25") if s == status else "transparent")
        self.refresh()

    def _set_type_filter(self, ttype: TicketType | None) -> None:
        self._type_filter = ttype
        for t, btn in self._type_buttons.items():
            btn.configure(fg_color=("gray75", "gray25") if t == ttype else "transparent")
        self.refresh()

    def _on_search_changed(self, *_args: object) -> None:
        self._search_query = self._search_var.get()
        self.refresh()

    def _get_tickets(self) -> list[Ticket]:
        if self._search_query.strip():
            tickets = self._repo.search(self._search_query.strip())
        else:
            tickets = self._repo.get_all()

        if self._status_filter is not None:
            tickets = [t for t in tickets if t.status == self._status_filter]
        if self._type_filter is not None:
            tickets = [t for t in tickets if t.type == self._type_filter]

        return tickets

    # ------------------------------------------------------------------
    # Refresh
    # ------------------------------------------------------------------

    def refresh(self) -> None:
        for widget in self._scroll_frame.winfo_children():
            widget.destroy()

        tickets = self._get_tickets()
        tickets.sort(key=lambda t: t.created_at, reverse=True)

        if not tickets:
            ctk.CTkLabel(
                self._scroll_frame,
                text="No tickets found.  Press Ctrl+N or click '+ New Ticket' to add one.",
                text_color=("gray50", "gray60"),
                font=ctk.CTkFont(size=theme.FONT_SIZE_BODY),
            ).grid(row=0, column=0, pady=60)
            return

        for i, ticket in enumerate(tickets):
            TicketCard(
                self._scroll_frame,
                ticket=ticket,
                on_edit=self._on_edit,
                on_delete=self._on_delete,
                on_analyse=self._on_analyse,
            ).grid(row=i, column=0, sticky="ew", pady=(0, 6))

    # ------------------------------------------------------------------
    # Dialog entry points
    # ------------------------------------------------------------------

    def open_new_dialog(self) -> None:
        TicketDialog(self, repo=self._repo, ticket=None, on_save=self.refresh)

    # ------------------------------------------------------------------
    # Callbacks from cards
    # ------------------------------------------------------------------

    def _on_edit(self, ticket: Ticket) -> None:
        TicketDialog(self, repo=self._repo, ticket=ticket, on_save=self.refresh)

    def _on_delete(self, ticket: Ticket) -> None:
        if ticket.id is not None:
            self._repo.delete(ticket.id)
            self.refresh()

    def _on_analyse(self, ticket: Ticket) -> None:
        from ui.dialogs.analyse_dialog import AnalyseDialog
        AnalyseDialog(self, repo=self._repo, ticket=ticket, on_save=self.refresh)
