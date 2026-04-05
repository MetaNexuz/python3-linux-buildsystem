import os
import sys

import pathlib
import shutil
import subprocess
import tempfile
import time
import re, glob 

import shlex
#from unittest import runner 

import requests
import tqdm 
import yaml
import json




from core.workspaces import *       # init_workspace, BUILD_DIR, ROOTFS_DIR
from core.rootfs import *           # create_root_dirs, create_config_files, create_device_nodes, build_minimal_rootfs
from core.busybox import *          # build_busybox
from core.permissions import *      # fix_permissions, check_and_fix_permissions


from utils.execute import *         # ProcessRunner, ProcessResult, run_command
from utils.configure import *       # ConfigManager, load_config, get_config
from utils.prepare import *         # download, extract





runner = ProcessRunner()





configs_dir = __file__.parent / "configs"




# workspace_dir = "/home/hexzhen3x7/metanexuz_workspace"
# build_dir = workspace_dir + "/build"
# downloads_dir = workspace_dir + "/downloads"
# work_dir = workspace_dir + "/work"
# outpur_dir = workspace_dir + "/output"
# rootfs_dir = workspace_dir + "/rootfs"










def load_defaults():
    print("Loading Default Configurations...")
    load_config("default.yaml")

    workspace_dir = get_config("paths.workspace")
    project_dir = get_config("paths.project")
    downloads_dir = get_config("paths.downloads")
    build_dir = get_config("paths.build")
    work_dir = get_config("paths.work")
    output_dir = get_config("paths.output")
    rootfs_dir = get_config("paths.rootfs")
    jobs = get_config("build.jobs", 1)

    print("[+] RootFS Buildsystem startet...")
    print("Workspace:", workspace_dir)
    print("Project:", project_dir)
    print("Downloads:", downloads_dir)
    print("Build:", build_dir)
    print("Work:", work_dir)
    print("Output:", output_dir)
    print("RootFS:", rootfs_dir)
    print("Jobs:", jobs)
    
    directorys = [workspace_dir, project_dir, downloads_dir, build_dir, work_dir, output_dir, rootfs_dir]
    return directorys
    




def setup_project(project_name: str):
    print("[+] Initialisiere Workspace und Verzeichnisstruktur...")
    init_workspace(project_name)

    print("Workspace dir:", WORKSPACE_DIR)
    print("Build dir:", BUILD_DIR)
    print("Work dir:", WORK_DIR)
    print("RootFS dir:", ROOTFS_DIR)
    print("Output dir:", OUTPUT_DIR)
    print("Downloads dir:", DOWNLOADS_DIR)

    print("[+] Arbeitsmappe und Projectordner erstellt")
    




def setup_rootfs():
    print("SettingUP: RootFS Verzeichnisstruktur und Basis-Config-Files...")
    build_minimal_rootfs(ROOTFS_DIR)
    print("[+] RootFS Verzeichnisstruktur und Basis-Config-Files erstellt")


    
    
    
    
def busybox_init():
    # print("1. Busybox Build Funktion testen")
    # load_config("default.yaml")
    # downloads = get_config("paths.downloads")
    # workspace = get_config("paths.workspace")
    # build_busybox(rootfs="workspace/rootfs")
    
    print(f"Building: Busybox by using: busybox.yaml \n && Downloads-Folder: {DOWNLOADS_DIR} \n && Build-Folder: {BUILD_DIR} \n && Rootfs-Folder: {ROOTFS_DIR}")
    build_busybox(
        config_file="busybox.yaml",      # Standard: configs/busybox.yaml
        configs_dir=configs_dir,                # Standard: configs/
        downloads_dir=DOWNLOADS_DIR,
        build_dir=BUILD_DIR,
        rootfs=ROOTFS_DIR
    )
    print("[+] BusyBox Build abgeschlossen")   





def fixit():
    print("[+] Test: Fix Permissions im rootfs: " + ROOTFS_DIR)
    fix_permissions(rootfs=ROOTFS_DIR)
    print("Permissions FIXED!!!")









def init_build():
    print("Starte Buildprozess...")
    
    print("1: Loading Default Configurations... \n ")
    directorys = load_defaults()
    for d in directorys:
        print("Directory:", d)
        return d
    
    print("\n[+] Default Configurations geladen \n ")
    
    print("\n")
    print("\n")
    
    
    print("1: Creating- Project's Workspace and Directories !!! \n ")
    setup_project("metanexuz")
    print("\n[+] Project's Workspace and Directories created \n ")
    
    print("2: Setting up RootFS Verzeichnisstruktur und Basis-Config-Files... \n ")
    setup_rootfs()
    print("2: RootFS Verzeichnisstruktur und Basis-Config-Files erstellt \n")
    
    
    print("[+] Initialisierung: Build BusyBox und Fix Permissions")
    busybox_init()
    fixit()
    print("[+] Build und Fix abgeschlossen")




def main():
    
    init_build()
    
    
    
    
    
    
    
    
    
if __name__ == "__main__":
    main()