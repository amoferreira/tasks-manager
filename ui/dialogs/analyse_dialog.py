from __future__ import annotations

from datetime import datetime
from typing import Callable

import customtkinter as ctk

from models.ticket import Ticket, TicketStatus
from storage.ticket_repo import TicketRepository
from ui import theme


class AnalyseDialog(ctk.CTkToplevel):
    """Prompt for analysis notes and mark the ticket as Analysed."""

    def __init__(
        self,
        parent: ctk.CTkFrame,
        repo: TicketRepository,
        ticket: Ticket,
        on_save: Callable[[], None],
    ) -> None:
        super().__init__(parent)
        self._repo = repo
        self._ticket = ticket
        self._on_save = on_save

        self.title(f"Analyse — {ticket.ticket_ref}")
        self.geometry("500x380")
        self.resizable(False, False)
        self.grab_set()
        self.focus()
        self.bind("<Escape>", lambda _: self.destroy())

        self._build()

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        p = theme.PADDING

        ctk.CTkLabel(
            self,
            text=f"{self._ticket.ticket_ref} — {self._ticket.title}",
            font=ctk.CTkFont(size=theme.FONT_SIZE_SUBTITLE, weight="bold"),
            anchor="w",
            wraplength=460,
        ).grid(row=0, column=0, sticky="ew", padx=p, pady=(p, 0))

        # Analysis Notes
        ctk.CTkLabel(self, text="Analysis Notes *", anchor="w").grid(
            row=1, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        self._notes_box = ctk.CTkTextbox(self, height=130)
        self._notes_box.grid(row=2, column=0, sticky="ew", padx=p)
        if self._ticket.analysis_notes:
            self._notes_box.insert("1.0", self._ticket.analysis_notes)

        # Resolution (optional)
        ctk.CTkLabel(self, text="Resolution (optional)", anchor="w").grid(
            row=3, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        self._resolution_box = ctk.CTkTextbox(self, height=70)
        self._resolution_box.grid(row=4, column=0, sticky="ew", padx=p)
        if self._ticket.resolution:
            self._resolution_box.insert("1.0", self._ticket.resolution)

        # Error
        self._error_label = ctk.CTkLabel(
            self, text="", text_color="#e74c3c", anchor="w",
            font=ctk.CTkFont(size=theme.FONT_SIZE_SMALL),
        )
        self._error_label.grid(row=5, column=0, sticky="ew", padx=p)

        # Buttons
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.grid(row=6, column=0, pady=p)
        ctk.CTkButton(
            btns, text="Cancel", fg_color="transparent", border_width=1,
            command=self.destroy,
        ).pack(side="left", padx=8)
        ctk.CTkButton(
            btns, text="Mark as Analysed", command=self._save
        ).pack(side="left")

    def _save(self) -> None:
        notes = self._notes_box.get("1.0", "end-1c").strip()
        if not notes:
            self._error_label.configure(text="Analysis notes are required.")
            return

        self._ticket.analysis_notes = notes
        self._ticket.resolution = self._resolution_box.get("1.0", "end-1c").strip()
        self._ticket.status = TicketStatus.ANALYSED
        self._ticket.analysed_at = datetime.now()

        self._repo.update(self._ticket)
        self._on_save()
        self.destroy()
