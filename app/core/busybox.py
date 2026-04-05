#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from pathlib import Path
import shutil
import os

from utils.configure import load_config
from utils.prepare import download, extract
from utils.execute import run


DEFAULT_VERSION = "1.37.0"


def build_busybox(
    config_file: str = "busybox.yaml",
    configs_dir: str = "configs",
    downloads_dir: str = "downloads",
    build_dir: str = "build",
    rootfs: str = "rootfs",
):
    """
    Lädt BusyBox-Konfiguration, lädt Archiv herunter,
    extrahiert es, ersetzt .config und installiert nach rootfs.
    """

    # ---------------------------------------------------------
    # CONFIG LADEN
    # ---------------------------------------------------------
    cfg = load_config(config_file, config_dir=configs_dir)

    version = cfg.get("version", DEFAULT_VERSION)
    url = cfg.get(
        "url",
        f"https://busybox.net/downloads/busybox-{version}.tar.bz2"
    )

    busybox_tar = Path(downloads_dir) / "busybox_archive.tar.gz"
    busybox_dir = Path(build_dir) / f"busybox-{version}"

    Path(downloads_dir).mkdir(parents=True, exist_ok=True)
    Path(build_dir).mkdir(parents=True, exist_ok=True)
    Path(rootfs).mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------------------
    # DOWNLOAD
    # ---------------------------------------------------------
    print(f"[+] Download BusyBox {version}")
    download(url, str(busybox_tar))

    # ---------------------------------------------------------
    # EXTRACT
    # ---------------------------------------------------------
    print(f"[+] Extract -> {busybox_dir}")
    extract(str(busybox_tar), str(build_dir))

    # Falls extract busybox-{version} nicht exakt erzeugt
    extracted_dir = Path(build_dir) / f"busybox-{version}"
    if extracted_dir.exists():
        busybox_dir = extracted_dir

    # ---------------------------------------------------------
    # DEFAULT CONFIG ERZEUGEN
    # ---------------------------------------------------------
    print("[+] Generating defconfig")
    run(["make", "defconfig"], cwd=str(busybox_dir), env=os.environ.copy())

    config_path = busybox_dir / ".config"
    oldconfig_path = busybox_dir / ".oldconfig"

    # ---------------------------------------------------------
    # .config -> .oldconfig sichern
    # ---------------------------------------------------------
    if config_path.exists() and not oldconfig_path.exists():
        print("[+] Backup .config -> .oldconfig")
        shutil.copy2(config_path, oldconfig_path)

    # ---------------------------------------------------------
    # CUSTOM .config EINSETZEN
    # ---------------------------------------------------------
    custom_config = Path(configs_dir) / ".config"

    if custom_config.exists():
        print("[+] Replacing BusyBox .config")
        shutil.copy2(custom_config, config_path)
    else:
        print("[!] No custom configs/.config found, using defconfig")

    # ---------------------------------------------------------
    # BUILD
    # ---------------------------------------------------------
    
    
    jobs = os.cpu_count() or 1
    print(f"[+] Building BusyBox with {jobs} jobs")
    run(["make", f"-j{jobs}"], cwd=str(busybox_dir), env=os.environ.copy())

    # ---------------------------------------------------------
    # INSTALL
    # ---------------------------------------------------------
    print(f"[+] Installing to {rootfs}")
    run(
        ["make", f"DESTDIR={rootfs}", "install"],
        cwd=str(busybox_dir),
        env=os.environ.copy()
    )

    print("[+] BusyBox build finished successfully")