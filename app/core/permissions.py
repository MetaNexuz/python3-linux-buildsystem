"""
permissions.py
Setzt und prüft sinnvolle Standard-Rechte für ein Linux-RootFS.

Ziele:
- Verzeichnisse: 0755
- normale Config-Dateien: 0644
- Executables (bin/sbin/init): 0755
- device nodes unter /dev: typische sichere Rechte
- symlinks werden nicht verändert
- optionaler Besitzerwechsel auf root:root

Dieses Modul nutzt bewusst utils.execute.run(), damit dein bestehendes
Buildsystem eine einheitliche Prozessausführung mit Live-Output behält.
"""

from __future__ import annotations

import os
import stat
from pathlib import Path
from typing import Optional

from utils.execute import run

EXEC_DIRS = {
    "bin",
    "sbin",
    "usr/bin",
    "usr/sbin",
    "usr/local/bin",
    "usr/local/sbin",
    "lib",
    "usr/lib",
}

CONFIG_DIRS = {
    "etc",
    "usr/share",
}

DEVICE_DEFAULTS = {
    "null": "0666",
    "zero": "0666",
    "random": "0666",
    "urandom": "0666",
    "tty": "0666",
    "console": "0600",
    "tty0": "0600",
    "tty1": "0600",
}


def _rel(rootfs: Path, path: Path) -> str:
    return str(path.relative_to(rootfs))


def _is_executable_path(rootfs: Path, path: Path) -> bool:
    rel = _rel(rootfs, path)

    if rel == "init":
        return True

    parent = str(path.parent.relative_to(rootfs)) if path.parent != rootfs else ""
    return parent in EXEC_DIRS


def _is_config_path(rootfs: Path, path: Path) -> bool:
    rel = _rel(rootfs, path)
    parent = str(path.parent.relative_to(rootfs)) if path.parent != rootfs else ""

    if parent in CONFIG_DIRS:
        return True

    return rel.endswith((".conf", ".cfg", ".ini", ".yaml", ".yml", ".json"))


def _device_mode(path: Path) -> str:
    return DEVICE_DEFAULTS.get(path.name, "0600")


def fix_permissions(rootfs: str, set_owner: bool = True) -> None:
    root = Path(rootfs).resolve()

    if not root.exists():
        raise FileNotFoundError(f"RootFS not found: {root}")

    print(f"[*] Fixing permissions in: {root}")
    run([f"chmod 0755 {root}"], cwd=str(root), env=None)

    for current, dirs, files in os.walk(root, topdown=True, followlinks=False):
        current_path = Path(current)

        for d in dirs:
            dpath = current_path / d
            if dpath.is_symlink():
                continue
            run([f"chmod 0755 {dpath}"], cwd=str(root), env=None)
            if set_owner:
                run([f"chown root:root {dpath}"], cwd=str(root), env=None)

        for f in files:
            fpath = current_path / f
            if fpath.is_symlink():
                continue

            st = os.lstat(fpath)
            mode = st.st_mode

            if stat.S_ISCHR(mode) or stat.S_ISBLK(mode):
                dev_mode = _device_mode(fpath)
                run([f"chmod {dev_mode} {fpath}"], cwd=str(root), env=None)
                if set_owner:
                    run([f"chown root:root {fpath}"], cwd=str(root), env=None)
                continue

            if _is_executable_path(root, fpath):
                run([f"chmod 0755 {fpath}"], cwd=str(root), env=None)
            elif _is_config_path(root, fpath):
                run([f"chmod 0644 {fpath}"], cwd=str(root), env=None)
            else:
                run([f"chmod 0644 {fpath}"], cwd=str(root), env=None)

            if set_owner:
                run([f"chown root:root {fpath}"], cwd=str(root), env=None)

    print("[+] Permissions fixed successfully")


def check_and_fix_permissions(rootfs: str, set_owner: bool = True) -> None:
    """
    Prüft alle Rechte und Besitzer des RootFS und korrigiert automatisch fehlerhafte Rechte.
    Gibt eine Übersicht über gefundene Abweichungen aus.
    """
    root = Path(rootfs).resolve()

    if not root.exists():
        raise FileNotFoundError(f"RootFS not found: {root}")

    issues = []

    for current, dirs, files in os.walk(root, topdown=True, followlinks=False):
        current_path = Path(current)

        for d in dirs:
            dpath = current_path / d
            if dpath.is_symlink():
                continue
            expected_mode = 0o755
            st_mode = stat.S_IMODE(os.lstat(dpath).st_mode)
            if st_mode != expected_mode:
                issues.append((dpath, oct(st_mode), oct(expected_mode)))

        for f in files:
            fpath = current_path / f
            if fpath.is_symlink():
                continue
            st = os.lstat(fpath)
            mode = stat.S_IMODE(st.st_mode)

            if stat.S_ISCHR(st.st_mode) or stat.S_ISBLK(st.st_mode):
                expected_mode = int(_device_mode(fpath), 8)
            elif _is_executable_path(root, fpath):
                expected_mode = 0o755
            else:
                expected_mode = 0o644

            if mode != expected_mode:
                issues.append((fpath, oct(mode), oct(expected_mode)))

    if issues:
        print(f"[!] Found {len(issues)} permission issues, fixing...")
        for path, current_mode, expected_mode in issues:
            print(f"Fixing {path}: {current_mode} -> {expected_mode}")
            run([f"chmod {expected_mode} {path}"], cwd=str(root), env=None)
            if set_owner:
                run([f"chown root:root {path}"], cwd=str(root), env=None)
        print("[+] All issues corrected")
    else:
        print("[+] No permission issues found")


__all__ = ["fix_permissions", "check_and_fix_permissions"]
