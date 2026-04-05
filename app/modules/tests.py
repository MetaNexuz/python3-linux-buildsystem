#!/usr/bin/env python3
# tests.py


cfg = load_config("default.yaml")
print("[+] Config erfolgreich geladen:\n")
config.dump()
print("\n[+] Beispiel Zugriff:")
print("DOWNLOADS_DIR =", get_config("paths.downloads"))




def test_run_command():
    print("[+] Test: run_command mit 'echo Hello World'")
    
    result = run_command("echo Hello World")
    print("Returncode:", result.returncode)
    print("Stdout:", result.stdout.strip())
    print("Stderr:", result.stderr.strip())
    print("Dauer:", result.duration, "Sekunden")
    
    testx = runner.run("echo Hello World", show_progress=False)
    print("Testx Returncode:", testx.returncode)
    print("Testx Stdout:", testx.stdout.strip())
    print("Testx Stderr:", testx.stderr.strip())
    print("Testx Dauer:", testx.duration, "Sekunden")   
    
    print("[+] execute.py - run() TEST: \n ")
    
    runner.run(["ls -l"], cwd="/home/hexzhen3x7")
    runner.run(["tree", "-L", "2"], cwd="/home/hexzhen3x7")
    
    print("command executor: test -> FINISHED !!!!")
    
    
    

def download_and_extract():
    print("[+] Test: Download und Extrahieren von BusyBox")
    file = download(
        "https://busybox.net/downloads/busybox-1.37.0.tar.bz2",
        "/tmp/downloads"
    )

    extract(file, "/home/hexzhen3x7/Downloads/extracted_busybox")
    print("[+] Download und Extraktion abgeschlossen")
    
    
    
