"""
archive_utils.py
================
Download- und Extract-Modul für dein RootFS-Buildsystem.

Features:
- download(url, dest): lädt Dateien via requests + tqdm
- extract(filename, dest): extrahiert viele Archivtypen via libarchive + tqdm
- Unterstützt u.a.: tar, tar.gz, tar.xz, tar.bz2, tar.zst, tar.lz, zip, cpio,
  und viele weitere Formate, sofern libarchive im System unterstützt wird.

Empfohlene Dependencies:
    pip install requests tqdm libarchive-c

System-Paket (Arch Linux):
    sudo pacman -S libarchive
"""

from __future__ import annotations

from pathlib import Path
import os
import shutil
import requests
from tqdm import tqdm

try:
    import libarchive.public as libarchive
except ImportError as exc:
    raise ImportError(
        "libarchive-c fehlt. Installiere es mit: pip install libarchive-c"
    ) from exc


CHUNK_SIZE = 1024 * 1024  # 1 MiB


def ensure_dir(path: str | os.PathLike) -> Path:
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path



def download(url: str, dest: str | os.PathLike, chunk_size: int = CHUNK_SIZE) -> Path:
    """
    Lädt eine Datei von URL nach dest herunter.

    Args:
        url: Download-URL
        dest: Zieldatei ODER Zielordner
        chunk_size: Streaming-Chunkgröße

    Returns:
        Path zur heruntergeladenen Datei
    """
    dest = Path(dest)

    # Falls dest ein Verzeichnis ist -> Dateiname aus URL übernehmen
    if dest.exists() and dest.is_dir() or str(dest).endswith("/"):
        ensure_dir(dest)
        filename = url.split("/")[-1] or "download.bin"
        dest = dest / filename
    else:
        ensure_dir(dest.parent)

    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        total = int(response.headers.get("content-length", 0))

        with open(dest, "wb") as f, tqdm(
            total=total,
            unit="B",
            unit_scale=True,
            unit_divisor=1024,
            desc=f"Downloading {dest.name}",
        ) as bar:
            for chunk in response.iter_content(chunk_size=chunk_size):
                if not chunk:
                    continue
                written = f.write(chunk)
                bar.update(written)

    return dest



def _safe_extract_path(base: Path, target: str) -> Path:
    """Verhindert Path Traversal beim Extrahieren."""
    target_path = (base / target).resolve()
    base_resolved = base.resolve()

    if not str(target_path).startswith(str(base_resolved)):
        raise ValueError(f"Unsicherer Archivpfad blockiert: {target}")

    return target_path



def extract(filename: str | os.PathLike, dest: str | os.PathLike) -> Path:
    """
    Extrahiert Archive nahezu aller Linux-Formate via libarchive.

    Unterstützte Formate hängen von libarchive ab:
    - tar, tar.gz, tar.xz, tar.bz2, tar.zst, tar.lz
    - zip
    - cpio
    - iso
    - xar
    - ar
    - viele weitere

    Args:
        filename: Archivdatei
        dest: Zielverzeichnis

    Returns:
        Zielpfad
    """
    archive_path = Path(filename)
    dest_path = ensure_dir(dest)

    # 1. Pass: Anzahl Einträge zählen für schöne Progressbar
    total_entries = 0
    for _ in libarchive.file_reader(str(archive_path)):
        total_entries += 1

    # 2. Pass: Extraktion
    with tqdm(total=total_entries, desc=f"Extracting {archive_path.name}", unit="files") as bar:
        for entry in libarchive.file_reader(str(archive_path)):
            target = _safe_extract_path(dest_path, entry.pathname)

            if entry.filetype.IFDIR:
                target.mkdir(parents=True, exist_ok=True)
                bar.update(1)
                continue

            target.parent.mkdir(parents=True, exist_ok=True)

            with open(target, "wb") as f:
                for block in entry.get_blocks():
                    f.write(block)

            # Rechte übernehmen, wenn möglich
            try:
                os.chmod(target, entry.mode)
            except Exception:
                pass

            bar.update(1)

    return dest_path


__all__ = ["download", "extract"]



# Beispiel:

# from app.core.archive_utils import download, extract
#
# file = download(
#     "https://busybox.net/downloads/busybox-1.37.0.tar.bz2",
#     "/tmp/downloads"
# )
#
# extract(file, "/tmp/rootfs-src")