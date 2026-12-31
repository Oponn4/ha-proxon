"""Temperaturhub der Wärmepumpe (v0.7.0).

Die Zuluft durchläuft erst den Wärmetauscher (danach misst T12 „Vor
Kondensator"), dann den Kondensator der Wärmepumpe und verlässt das Gerät
als T1 Zuluft. T1 − T12 ist also das, was die Wärmepumpe an der Zuluft
ändert: positiv beim Heizen, negativ beim Kühlen.

Eine Wärmeleistung (m³/h × 0,34 × ΔT) folgt daraus erst, wenn die Luftmenge
bekannt ist. Die Anlage liefert sie nicht (Input 26 und der K-Faktor stehen
auf 0), deshalb gibt es hier bewusst keinen Leistungswert.

Bewusst frei von Home-Assistant-Importen, damit ohne HA testbar.
"""
from __future__ import annotations

# Mehr als das schafft die Wärmepumpe an der Zuluft nicht. Ein Wert außerhalb
# heißt: einer der beiden Fühler hat einen Geisterwert geliefert.
HUB_MIN_K = -30.0
HUB_MAX_K = 40.0


def temperaturhub(t1_zuluft: float | None, t12_vor_kondensator: float | None) -> float | None:
    """T1 − T12 in Kelvin, auf 0,01 K gerundet; None bei fehlendem oder unplausiblem Wert."""
    if t1_zuluft is None or t12_vor_kondensator is None:
        return None
    hub = round(float(t1_zuluft) - float(t12_vor_kondensator), 2)
    if not HUB_MIN_K <= hub <= HUB_MAX_K:
        return None
    return hub
