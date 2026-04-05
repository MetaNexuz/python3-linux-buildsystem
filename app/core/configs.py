from pathlib import Path
from tqdm import tqdm
from utils.execute import run_command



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
