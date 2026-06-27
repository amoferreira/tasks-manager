from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from models.ticket import Ticket, TicketStatus
from ui import theme


class TicketCard(ctk.CTkFrame):
    def __init__(
        self,
        parent: ctk.CTkScrollableFrame,
        ticket: Ticket,
        on_edit: Callable[[Ticket], None],
        on_delete: Callable[[Ticket], None],
        on_analyse: Callable[[Ticket], None],
    ) -> None:
        super().__init__(parent, corner_radius=theme.CARD_CORNER_RADIUS)
        self._ticket = ticket
        self._on_edit = on_edit
        self._on_delete = on_delete
        self._on_analyse = on_analyse

        self.grid_columnconfigure(1, weight=1)
        self._build()

    def _build(self) -> None:
        ticket = self._ticket
        type_colour = theme.TICKET_TYPE_COLOURS.get(ticket.type.value, "#95a5a6")

        # ── Left type bar ──────────────────────────────────────────────
        bar = ctk.CTkFrame(self, width=6, corner_radius=0, fg_color=type_colour)
        bar.grid(row=0, column=0, rowspan=3, sticky="ns", padx=(0, 10))
        bar.grid_propagate(False)

        # ── Header: ref badge + title ──────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=1, sticky="ew", padx=(0, theme.PADDING), pady=(theme.PADDING, 2))
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header,
            text=ticket.ticket_ref,
            fg_color=type_colour,
            corner_radius=4,
            text_color="white",
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL, weight="bold"),
            padx=8,
            pady=1,
        ).grid(row=0, column=0, padx=(0, 8))

        ctk.CTkLabel(
            header,
            text=ticket.title,
            font=ctk.CTkFont(size=theme.FONT_SIZE_BODY, weight="bold"),
            anchor="w",
        ).grid(row=0, column=1, sticky="ew")

        # ── Description ────────────────────────────────────────────────
        if ticket.description:
            desc = ticket.description[:140] + ("…" if len(ticket.description) > 140 else "")
            ctk.CTkLabel(
                self,
                text=desc,
                font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                text_color=("gray40", "gray65"),
                anchor="w",
                wraplength=540,
                justify="left",
            ).grid(row=1, column=1, sticky="ew", padx=(0, theme.PADDING), pady=(0, 4))

        # ── Meta row ───────────────────────────────────────────────────
        meta = ctk.CTkFrame(self, fg_color="transparent")
        meta.grid(row=2, column=1, sticky="ew", padx=(0, theme.PADDING), pady=(0, theme.PADDING))

        status_colour = theme.STATUS_COLOURS.get(ticket.status.value, "#95a5a6")
        ctk.CTkLabel(
            meta,
            text=theme.STATUS_LABELS.get(ticket.status.value, ticket.status.value),
            fg_color=status_colour,
            corner_radius=4,
            text_color="white",
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
            padx=8,
            pady=1,
        ).grid(row=0, column=0, padx=(0, 8))

        ctk.CTkLabel(
            meta,
            text=ticket.type.value.capitalize(),
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
            text_color=type_colour,
        ).grid(row=0, column=1, padx=(0, 8))

        if ticket.tags:
            ctk.CTkLabel(
                meta,
                text="  ".join(f"#{t}" for t in ticket.tags[:4]),
                font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
                text_color=("gray45", "gray65"),
            ).grid(row=0, column=2)

        # ── Action buttons ─────────────────────────────────────────────
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=0, column=2, rowspan=3, padx=theme.PADDING, pady=theme.PADDING, sticky="ns")

        if ticket.status == TicketStatus.PENDING:
            ctk.CTkButton(
                actions,
                text="Analyse",
                width=80,
                height=28,
                fg_color="#3498db",
                hover_color="#2980b9",
                command=lambda: self._on_analyse(self._ticket),
            ).pack(pady=(0, 4))

        ctk.CTkButton(
            actions,
            text="Edit",
            width=80,
            height=28,
            fg_color="transparent",
            border_width=1,
            command=lambda: self._on_edit(self._ticket),
        ).pack(pady=(0, 4))

        ctk.CTkButton(
            actions,
            text="Delete",
            width=80,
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
            text=f'Delete ticket "{self._ticket.ticket_ref} — {self._ticket.title}"?',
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
            command=lambda: (dlg.destroy(), self._on_delete(self._ticket)),
        ).pack(side="left")
