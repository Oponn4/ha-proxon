"""Temperaturhub der Wärmepumpe: T1 Zuluft − T12 vor Kondensator (v0.7.0)."""
from __future__ import annotations

from pathlib import Path

import pytest

from conftest import waermepumpe

hub = waermepumpe.temperaturhub
KOMPONENTE = Path(__file__).resolve().parents[1] / "custom_components" / "proxon"


def test_heizen_positiver_hub():
    # Verdichter läuft, Wärmepumpe heizt die Zuluft nach.
    assert hub(31.4, 19.5) == pytest.approx(11.9)


def test_verdichter_steht_kaum_hub():
    # Gemessen 2026-12-31 16:32, Verdichter aus: T1 17,3 °C, T12 19,5 °C.
    # Negativprobe: ohne Wärmepumpe kein Heizhub, die Zuluft kühlt im Kanal sogar leicht ab.
    assert hub(17.3, 19.5) == pytest.approx(-2.2)


def test_kuehlen_negativer_hub():
    assert hub(16.0, 24.5) == pytest.approx(-8.5)


def test_fehlender_fuehler_ergibt_unbekannt():
    assert hub(None, 19.5) is None
    assert hub(31.4, None) is None


def test_geisterwert_wird_verworfen():
    # 128 °C kam früher als Geisterframe über die Bridge.
    assert hub(128.0, 19.5) is None
    assert hub(-20.0, 30.0) is None


def test_coordinator_legt_den_hub_ab():
    quelle = (KOMPONENTE / "coordinator.py").read_text(encoding="utf-8")
    assert 'data["wp_temperaturhub"] = temperaturhub(' in quelle
    sensor = (KOMPONENTE / "sensor.py").read_text(encoding="utf-8")
    assert 'data_key="wp_temperaturhub"' in sensor


def test_neue_sensoren_haben_uebersetzungen():
    import json

    for datei in ("strings.json", "translations/de.json", "translations/en.json"):
        sensoren = json.loads((KOMPONENTE / datei).read_text(encoding="utf-8"))["entity"]["sensor"]
        for key in ("t12_vor_kondensator", "wp_temperaturhub", "stufe_zuluft",
                    "ansteuerung_zuluft", "ansteuerung_abluft"):
            assert key in sensoren, f"{key} fehlt in {datei}"
