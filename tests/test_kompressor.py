"""Kompressor aktiv: Quelle ist die Drehzahl, nicht Register 162 (v0.6.9).

Werte aus der echten Anlage, 2026-12-31: Verdichter lief bis 16:15 mit
~4.750 U/min, Register 162 stand dabei auf 0; ab ~16:19 stand er, 162 = 1.
"""
from __future__ import annotations

from pathlib import Path

from conftest import kompressor

laeuft = kompressor.kompressor_laeuft
KOMPONENTE = Path(__file__).resolve().parents[1] / "custom_components" / "proxon"


def test_laeuft_bei_drehzahl():
    # Gemessen: Verdichter dreht, Status-Register 162 = 0.
    assert laeuft({"kompressor_drehzahl": 4750, "kompressor_status": 0}) is True


def test_steht_bei_drehzahl_null():
    # Negativprobe, gemessen: Verdichter steht, Register 162 = 1.
    # Mit der alten Logik (162 == 1) wäre das „läuft" gewesen.
    assert laeuft({"kompressor_drehzahl": 0, "kompressor_status": 1}) is False


def test_auslaufen_zaehlt_als_laufen():
    # Beim Auslaufen ist die Leistung schon 0, die Drehzahl noch nicht.
    assert laeuft({"kompressor_drehzahl": 914, "kompressor_leistung": 0.0}) is True


def test_status_register_allein_entscheidet_nichts():
    assert laeuft({"kompressor_status": 1}) is None
    assert laeuft({"kompressor_status": 0}) is None


def test_lesefehler_ergibt_unbekannt():
    assert laeuft({}) is None
    assert laeuft({"kompressor_drehzahl": None}) is None
    assert laeuft({"kompressor_drehzahl": "kaputt"}) is None


def test_binaersensor_und_klima_nutzen_die_drehzahl():
    bs = (KOMPONENTE / "binary_sensor.py").read_text(encoding="utf-8")
    abschnitt = bs.split('key="kompressor_aktiv"')[1].split("ProxonBinarySensorDescription(")[0]
    assert 'data_key="kompressor_status"' not in abschnitt
    assert "kompressor_laeuft(self.coordinator.data)" in bs

    klima = (KOMPONENTE / "climate.py").read_text(encoding="utf-8")
    assert 'get("kompressor_status")' not in klima
    assert klima.count("kompressor_laeuft(self.coordinator.data)") == 2
