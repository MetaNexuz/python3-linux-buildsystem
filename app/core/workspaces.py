import os
from pathlib import Path

# Funktion zum Erstellen von Workspace und Unterordnern
def setup_workspace(project_name: str, base_dir: str = "/home/hexzhen3x7/Development"):
    """
    Erstellt den Projekt-Workspace und alle Standard-Unterordner.
    Setzt die Berechtigungen für die Ordner.
    """
    base_path = Path(base_dir) / project_name

    # Definiere Unterordner
    folders = {
        "workspace": base_path,
        "build": base_path / "build",
        "work": base_path / "work",
        "rootfs": base_path / "rootfs",
        "output": base_path / "output",
        "downloads": base_path / "downloads"
    }

    # Erstellen und Berechtigungen setzen
    for name, path in folders.items():
        path.mkdir(parents=True, exist_ok=True)
        # Berechtigungen: 755 für alle Ordner, außer sensitive Ordner wie rootfs = 700
        perm = 0o700 if name == "rootfs" else 0o755
        path.chmod(perm)

    return folders

# Beispiel: beim Importen des Moduls, Workspace global setzen
# DU kannst project_name dynamisch in main.py übergeben
WORKSPACE_DIR = None
BUILD_DIR = None
WORK_DIR = None
ROOTFS_DIR = None
OUTPUT_DIR = None
DOWNLOADS_DIR = None

def init_workspace(project_name: str):
    global WORKSPACE_DIR, BUILD_DIR, WORK_DIR, ROOTFS_DIR, OUTPUT_DIR, DOWNLOADS_DIR
    paths = setup_workspace(project_name)
    WORKSPACE_DIR = paths['workspace']
    BUILD_DIR = paths['build']
    WORK_DIR = paths['work']
    ROOTFS_DIR = paths['rootfs']
    OUTPUT_DIR = paths['output']
    DOWNLOADS_DIR = paths['downloads']
    return paths