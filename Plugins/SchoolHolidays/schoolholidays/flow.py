"""Flow Launcher JSON-RPC layer: converts items to Flow results and handles actions."""
from __future__ import annotations

import json
import webbrowser
from datetime import date
from pathlib import Path

from . import clipboard, dates
from .calendar import Kind
from .query import Item, search

OFFICIAL_URL = ("https://www.vlaanderen.be/onderwijs-en-vorming/wat-mag-en-moet-op-school/"
                "schoolvakanties-vrije-dagen-en-afwezigheden/schoolvakanties")

ICONS = {
    Kind.VACATION: "Images\\vacation.png",
    Kind.FREE_DAY: "Images\\freeday.png",
    Kind.PUBLIC_HOLIDAY: "Images\\holiday.png",
    None: "Images\\icon.png",
}


class FlowPlugin:
    def __init__(self, plugin_dir: Path):
        self.plugin_dir = plugin_dir
        self.keyword = self._read_keyword()

    def _read_keyword(self) -> str:
        try:
            manifest = json.loads((self.plugin_dir / "plugin.json").read_text(encoding="utf-8"))
            return manifest.get("ActionKeyword", "vak")
        except (OSError, ValueError):
            return "vak"

    # -- results -------------------------------------------------------------

    def _result(self, item: Item, score: int) -> dict:
        kind = item.period.kind if item.period else None
        result = {
            "Title": item.title,
            "SubTitle": item.subtitle,
            "IcoPath": ICONS.get(kind, ICONS[None]),
            "Score": score,
            "ContextData": self._context(item),
        }
        if item.change_query is not None:
            result["JsonRPCAction"] = self._change_query_action(item.change_query)
        elif item.copy_text:
            result["JsonRPCAction"] = {"method": "copy", "parameters": [item.copy_text]}
        return result

    def _change_query_action(self, text: str) -> dict:
        query = f"{self.keyword} {text}".rstrip() + (" " if not text else "")
        return {"method": "Flow.Launcher.ChangeQuery", "parameters": [query, True],
                "dontHideAfterAction": True}

    @staticmethod
    def _context(item: Item) -> dict:
        context = {"copy": item.copy_text, "school_year": item.school_year}
        if item.period:
            context["numeric"] = f"{item.period.name}: " + dates.span(
                item.period.start, item.period.end, "numeric")
        return context

    # -- JSON-RPC methods ------------------------------------------------------

    def query(self, text: str) -> list[dict]:
        items = search(text, date.today())
        return [self._result(item, 1000 - index * 10) for index, item in enumerate(items)]

    def context_menu(self, context: dict) -> list[dict]:
        context = context or {}
        menu = []
        if context.get("copy"):
            menu.append({"Title": "Kopieer (voluit)", "SubTitle": context["copy"],
                         "IcoPath": ICONS[None],
                         "JsonRPCAction": {"method": "copy", "parameters": [context["copy"]]}})
        if context.get("numeric"):
            menu.append({"Title": "Kopieer (cijfers)", "SubTitle": context["numeric"],
                         "IcoPath": ICONS[None],
                         "JsonRPCAction": {"method": "copy", "parameters": [context["numeric"]]}})
        year = context.get("school_year")
        if year:
            label = f"{year}-{year + 1}"
            menu.append({"Title": f"Toon schooljaar {label}",
                         "SubTitle": "Alle vakanties en vrije dagen van dit schooljaar",
                         "IcoPath": ICONS[None],
                         "JsonRPCAction": self._change_query_action(label)})
        menu.append({"Title": "Open de officiële kalender",
                     "SubTitle": "onderwijs.vlaanderen.be: schoolvakanties",
                     "IcoPath": ICONS[None],
                     "JsonRPCAction": {"method": "open_url", "parameters": [OFFICIAL_URL]}})
        return menu

    @staticmethod
    def copy(text: str) -> None:
        clipboard.copy(text)

    @staticmethod
    def open_url(url: str) -> None:
        webbrowser.open(url)

    # -- dispatch ----------------------------------------------------------------

    def handle(self, request: dict) -> dict | None:
        method = request.get("method", "query")
        params = request.get("parameters") or []
        try:
            if method == "query":
                return {"result": self.query(params[0] if params else "")}
            if method == "context_menu":
                return {"result": self.context_menu(params[0] if params else {})}
            if method == "copy":
                self.copy(params[0])
            elif method == "open_url":
                self.open_url(params[0])
            return None
        except Exception as error:  # show the problem in Flow instead of failing silently
            return {"result": [{"Title": "Schoolvakanties: er ging iets mis",
                                "SubTitle": f"{type(error).__name__}: {error}",
                                "IcoPath": ICONS[None]}]}
