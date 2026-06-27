from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from models.ticket import Ticket, TicketStatus, TicketType
from storage.ticket_repo import TicketRepository
from ui import theme

_TYPE_TO_LABEL: dict[TicketType, str] = {
    TicketType.BUG: "Bug",
    TicketType.FEATURE: "Feature",
    TicketType.SUPPORT: "Support",
    TicketType.OTHER: "Other",
}
_LABEL_TO_TYPE: dict[str, TicketType] = {v: k for k, v in _TYPE_TO_LABEL.items()}

_STATUS_TO_LABEL: dict[TicketStatus, str] = {
    TicketStatus.PENDING: "Pending",
    TicketStatus.ANALYSED: "Analysed",
    TicketStatus.RESOLVED: "Resolved",
    TicketStatus.ESCALATED: "Escalated",
}
_LABEL_TO_STATUS: dict[str, TicketStatus] = {v: k for k, v in _STATUS_TO_LABEL.items()}


class TicketDialog(ctk.CTkToplevel):
    def __init__(
        self,
        parent: ctk.CTkFrame,
        repo: TicketRepository,
        ticket: Ticket | None,
        on_save: Callable[[], None],
    ) -> None:
        super().__init__(parent)
        self._repo = repo
        self._ticket = ticket
        self._on_save = on_save

        self.title("Edit Ticket" if ticket else "New Ticket")
        self.geometry("520x640")
        self.resizable(False, False)
        self.grab_set()
        self.focus()
        self.bind("<Escape>", lambda _: self.destroy())

        self._build()
        if ticket:
            self._populate(ticket)

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        p = theme.PADDING
        row = 0

        # Ticket Ref
        ctk.CTkLabel(self, text="Ticket Reference *", anchor="w").grid(
            row=row, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        row += 1
        self._ref_entry = ctk.CTkEntry(self, placeholder_text="e.g. PROJ-123")
        self._ref_entry.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Title
        ctk.CTkLabel(self, text="Title *", anchor="w").grid(
            row=row, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        row += 1
        self._title_entry = ctk.CTkEntry(self, placeholder_text="Short summary")
        self._title_entry.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Description
        ctk.CTkLabel(self, text="Description", anchor="w").grid(
            row=row, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        row += 1
        self._desc_box = ctk.CTkTextbox(self, height=70)
        self._desc_box.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Type + Status
        ts = ctk.CTkFrame(self, fg_color="transparent")
        ts.grid(row=row, column=0, sticky="ew", padx=p, pady=(p, 0))
        ts.grid_columnconfigure((0, 1), weight=1)
        row += 1

        ctk.CTkLabel(ts, text="Type", anchor="w").grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(ts, text="Status", anchor="w").grid(
            row=0, column=1, sticky="ew", padx=(p, 0)
        )

        self._type_var = ctk.StringVar(value="Other")
        ctk.CTkOptionMenu(
            ts, variable=self._type_var, values=list(_LABEL_TO_TYPE.keys())
        ).grid(row=1, column=0, sticky="ew", pady=(2, 0))

        self._status_var = ctk.StringVar(value="Pending")
        ctk.CTkOptionMenu(
            ts, variable=self._status_var, values=list(_LABEL_TO_STATUS.keys())
        ).grid(row=1, column=1, sticky="ew", padx=(p, 0), pady=(2, 0))

        # Analysis Notes
        ctk.CTkLabel(self, text="Analysis Notes", anchor="w").grid(
            row=row, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        row += 1
        self._analysis_box = ctk.CTkTextbox(self, height=70)
        self._analysis_box.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Resolution
        ctk.CTkLabel(self, text="Resolution", anchor="w").grid(
            row=row, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        row += 1
        self._resolution_box = ctk.CTkTextbox(self, height=50)
        self._resolution_box.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Tags
        ctk.CTkLabel(self, text="Tags (comma-separated)", anchor="w").grid(
            row=row, column=0, sticky="ew", padx=p, pady=(p, 0)
        )
        row += 1
        self._tags_entry = ctk.CTkEntry(self, placeholder_text="e.g. ui, critical")
        self._tags_entry.grid(row=row, column=0, sticky="ew", padx=p)
        row += 1

        # Error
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

    def _populate(self, ticket: Ticket) -> None:
        self._ref_entry.insert(0, ticket.ticket_ref)
        self._title_entry.insert(0, ticket.title)
        self._desc_box.insert("1.0", ticket.description)
        self._type_var.set(_TYPE_TO_LABEL.get(ticket.type, "Other"))
        self._status_var.set(_STATUS_TO_LABEL.get(ticket.status, "Pending"))
        if ticket.analysis_notes:
            self._analysis_box.insert("1.0", ticket.analysis_notes)
        if ticket.resolution:
            self._resolution_box.insert("1.0", ticket.resolution)
        self._tags_entry.insert(0, ", ".join(ticket.tags))

    # ------------------------------------------------------------------
    # Save
    # ------------------------------------------------------------------

    def _save(self) -> None:
        ref = self._ref_entry.get().strip()
        title = self._title_entry.get().strip()

        if not ref:
            self._error_label.configure(text="Ticket reference is required.")
            return
        if not title:
            self._error_label.configure(text="Title is required.")
            return

        description = self._desc_box.get("1.0", "end-1c").strip()
        analysis_notes = self._analysis_box.get("1.0", "end-1c").strip()
        resolution = self._resolution_box.get("1.0", "end-1c").strip()
        ticket_type = _LABEL_TO_TYPE[self._type_var.get()]
        status = _LABEL_TO_STATUS[self._status_var.get()]
        raw_tags = self._tags_entry.get().strip()
        tags = [t.strip() for t in raw_tags.split(",") if t.strip()] if raw_tags else []

        if self._ticket is None:
            self._repo.add(
                Ticket(
                    ticket_ref=ref,
                    title=title,
                    description=description,
                    type=ticket_type,
                    status=status,
                    analysis_notes=analysis_notes,
                    resolution=resolution,
                    tags=tags,
                )
            )
        else:
            self._ticket.ticket_ref = ref
            self._ticket.title = title
            self._ticket.description = description
            self._ticket.type = ticket_type
            self._ticket.status = status
            self._ticket.analysis_notes = analysis_notes
            self._ticket.resolution = resolution
            self._ticket.tags = tags
            self._repo.update(self._ticket)

        self._on_save()
        self.destroy()
