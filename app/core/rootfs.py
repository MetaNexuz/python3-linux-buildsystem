from pathlib import Path
from tqdm import tqdm
from utils.execute import run_command

def create_root_dirs(rootfs_dir: Path):
    """Erstellt bekannte RootFS Verzeichnisse inkl. Unterordner mit Standardrechten"""
    dirs = [
        "bin", "sbin", "etc", "proc", "sys", "dev",
        "usr/bin", "usr/sbin", "usr/lib", "usr/include", "usr/share",
        "var", "var/log", "var/tmp", "tmp", "home", "root", "mnt", "media", "lib", "lib64"
    ]
    
    print("Creating root directories...")
    for d in tqdm(dirs):
        path = rootfs_dir / d
        path.mkdir(parents=True, exist_ok=True)
    
    # /tmp und /var/tmp sticky bit
    for tmp_dir in ["tmp", "var/tmp"]:
        path = rootfs_dir / tmp_dir
        run_command(["chmod", "1777", str(path)])
        run_command(["chown", "0:0", str(path)])
    
    # Alle Verzeichnisse auf root:root setzen
    for path in rootfs_dir.rglob("*"):
        if path.is_dir():
            run_command(["chown", "0:0", str(path)])

def create_config_files(rootfs_dir: Path):
    """Erstellt Basis-Config-Files in /etc und BusyBox Init-Skript"""
    etc_dir = rootfs_dir / "etc"
    etc_dir.mkdir(parents=True, exist_ok=True)

    config_files = ["fstab", "passwd", "group", "hostname", "hosts", "inittab", "resolv.conf"]
    
    print("Creating /etc config files...")
    for cfg in tqdm(config_files):
        cfg_file = etc_dir / cfg
        if not cfg_file.exists():
            cfg_file.touch()
        run_command(["chown", "0:0", str(cfg_file)])
        run_command(["chmod", "644", str(cfg_file)])
    
    # BusyBox init script
    init_path = rootfs_dir / "init"
    init_content = """#!/bin/sh
mount -t proc proc /proc
mount -t sysfs sys /sys
echo "Starting BusyBox init..."
exec /bin/sh
"""
    init_path.write_text(init_content)
    run_command(["chmod", "755", str(init_path)])
    run_command(["chown", "0:0", str(init_path)])

def create_device_nodes(rootfs_dir: Path):
    """Erstellt typische Device Nodes im RootFS"""
    dev_dir = rootfs_dir / "dev"
    dev_dir.mkdir(parents=True, exist_ok=True)
    
    devices = [
        ("console", "c", 5, 1),
        ("null", "c", 1, 3),
        ("zero", "c", 1, 5),
        ("tty", "c", 5, 0),
        ("random", "c", 1, 8),
        ("urandom", "c", 1, 9),
    ]
    
    print("Creating device nodes...")
    for name, typ, major, minor in tqdm(devices):
        path = dev_dir / name
        if not path.exists():
            run_command(["mknod", str(path), typ, str(major), str(minor)])
        run_command(["chmod", "666", str(path)])
        run_command(["chown", "0:0", str(path)])

def build_minimal_rootfs(rootfs_dir: str):
    """Wrapper-Funktion: erstellt alles in einem Schritt"""
    rootfs_path = Path(rootfs_dir)
    create_root_dirs(rootfs_path)
    create_config_files(rootfs_path)
    create_device_nodes(rootfs_path)
    print(f"Minimal RootFS erfolgreich erstellt unter: {rootfs_dir}")