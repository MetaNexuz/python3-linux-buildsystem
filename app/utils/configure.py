"""
configure.py
Zentrale Konfigurationsverwaltung für das Python3 Linux RootFS Buildsystem.

Features:
- YAML-Dateien aus app/configs laden
- Beliebige Config-Datei auswählen (z.B. default.yaml)
- Werte rekursiv auslesen
- Optional als Umgebungsvariablen exportieren
- Im gesamten Buildsystem wiederverwendbar
- Dot-Notation Zugriff auf verschachtelte YAML-Werte
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


class ConfigManager:
    def __init__(self, config_dir: Optional[str] = None):
        base_dir = Path(__file__).resolve().parent.parent
        self.config_dir = Path(config_dir) if config_dir else base_dir / "configs"
        self.data: Dict[str, Any] = {}

    def load(self, filename: str = "default.yaml", export_env: bool = True) -> Dict[str, Any]:
        """Lädt eine YAML-Datei aus dem configs-Ordner."""
        path = self.config_dir / filename

        if not path.exists():
            raise FileNotFoundError(f"Config-Datei nicht gefunden: {path}")

        with path.open("r", encoding="utf-8") as f:
            self.data = yaml.safe_load(f) or {}

        if export_env:
            self.export_to_env()

        return self.data

    def export_to_env(self, prefix: str = "") -> None:
        """Exportiert alle Config-Werte rekursiv in os.environ."""
        flat = self.flatten_dict(self.data)

        for key, value in flat.items():
            env_key = f"{prefix}{key}".upper()
            os.environ[env_key] = str(value)

    def flatten_dict(self, data: Dict[str, Any], parent: str = "") -> Dict[str, Any]:
        """Macht aus verschachtelten YAML-Daten flache KEY_VALUE Paare."""
        result: Dict[str, Any] = {}

        for key, value in data.items():
            new_key = f"{parent}_{key}" if parent else key

            if isinstance(value, dict):
                result.update(self.flatten_dict(value, new_key))
            else:
                result[new_key] = value

        return result

    def get(self, key: str, default: Any = None) -> Any:
        """Liest Werte per Dot-Notation, z.B. paths.downloads"""
        current = self.data

        for part in key.split("."):
            if not isinstance(current, dict):
                return default
            current = current.get(part, default)
            if current == default:
                break

        return current

    def dump(self) -> None:
        """Gibt alle geladenen Config-Werte formatiert aus."""
        import pprint

        pprint.pprint(self.data, sort_dicts=False)


# Globale Singleton-Instanz für das gesamte Buildsystem
config = ConfigManager()


# Komfortfunktionen für schnellen Import

def load_config(filename: str = "default.yaml", export_env: bool = True) -> Dict[str, Any]:
    return config.load(filename, export_env)


def get_config(key: str, default: Any = None) -> Any:
    return config.get(key, default)


# if __name__ == "__main__":
#     cfg = load_config("default.yaml")
#     print("[+] Config erfolgreich geladen:\n")
#     config.dump()

#     print("\n[+] Beispiel Zugriff:")
#     print("DOWNLOADS_DIR =", get_config("paths.downloads"))
