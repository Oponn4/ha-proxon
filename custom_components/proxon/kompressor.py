"""Läuft der Verdichter der FWT? (v0.6.9)

Bis v0.6.8 hing „Kompressor aktiv" an Input-Register 162 („Status
Kompressor") mit `== 1`. Das Register meint aber nicht „läuft": an der
echten Anlage (Messung 2026-12-31) steht es auf 1, wenn der Verdichter
steht, und auf 0, solange er läuft und noch einige Minuten danach. Der
Binärsensor war damit über Wochen genau verkehrt herum, und die
Klima-Entity meldete beim Heizen „Leerlauf".

Belegt zuverlässig ist die Drehzahl (Input-Register 190): > 0 genau dann,
wenn der Verdichter dreht. Die Leistung (Register 171) taugt nicht als
Quelle, weil sie beim Auslaufen schon 0 ist, während er noch dreht.

Bewusst frei von Home-Assistant-Importen, damit ohne HA testbar.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

DATA_KEY = "kompressor_drehzahl"


def kompressor_laeuft(data: Mapping[str, Any]) -> bool | None:
    """True, wenn der Verdichter dreht; None, wenn die Drehzahl fehlt."""
    drehzahl = data.get(DATA_KEY)
    if drehzahl is None:
        return None
    try:
        return float(drehzahl) > 0
    except (TypeError, ValueError):
        return None
