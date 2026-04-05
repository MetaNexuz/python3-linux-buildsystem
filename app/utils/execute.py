"""
process_runner.py

Eine robuste Python3-Bibliothek für Linux, um Commands/Prozesse mit:
- Live stdout/stderr Ausgabe
- string ODER list commands
- cwd Support
- env Support
- optionaler tqdm Progressbar mit ETA
- Rückgabe von Exitcode + gesammelten Outputs

Ideal für Buildsysteme, RootFS-Builder, Compiler-Pipelines, Toolchains.
"""

from __future__ import annotations

import os
import shlex
import subprocess
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from queue import Queue, Empty
from typing import Iterable, Optional, Union

from tqdm import tqdm


CommandType = Union[str, list[str], tuple[str, ...]]


@dataclass
class ProcessResult:
    returncode: int
    stdout: str
    stderr: str
    duration: float
    command: CommandType


class ProcessRunner:
    """Live Linux subprocess runner mit stdout/stderr streaming."""

    def __init__(self, default_cwd: Optional[Union[str, Path]] = None):
        self.default_cwd = Path(default_cwd).expanduser() if default_cwd else None

    @staticmethod
    def _normalize_command(command: CommandType, shell: bool) -> Union[str, list[str]]:
        if isinstance(command, str):
            return command if shell else shlex.split(command)
        return list(command)

    @staticmethod
    def _reader_thread(pipe, queue: Queue, pipe_name: str):
        try:
            for line in iter(pipe.readline, ""):
                if line:
                    queue.put((pipe_name, line))
        finally:
            pipe.close()

    def run(
        self,
        command: CommandType,
        cwd: Optional[Union[str, Path]] = None,
        env: Optional[dict[str, str]] = None,
        shell: bool = False,
        check: bool = False,
        show_progress: bool = True,
        expected_duration: Optional[float] = None,
        encoding: str = "utf-8",
    ) -> ProcessResult:
        """
        Führt einen Prozess aus und streamt stdout/stderr live.

        Args:
            command: string command oder list[str]
            cwd: Arbeitsverzeichnis
            env: zusätzliche Environment-Variablen
            shell: shell=True falls Pipes/&& etc benötigt werden
            check: wirft RuntimeError bei Fehlercode
            show_progress: tqdm Fortschritt anzeigen
            expected_duration: erwartete Laufzeit in Sekunden für ETA
            encoding: stdout/stderr Encoding
        """

        run_cwd = Path(cwd).expanduser() if cwd else self.default_cwd
        merged_env = os.environ.copy()
        if env:
            merged_env.update(env)

        normalized = self._normalize_command(command, shell=shell)

        process = subprocess.Popen(
            normalized,
            cwd=str(run_cwd) if run_cwd else None,
            env=merged_env,
            shell=shell,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True,
            encoding=encoding,
        )

        q: Queue = Queue()
        stdout_buffer: list[str] = []
        stderr_buffer: list[str] = []

        threads = [
            threading.Thread(target=self._reader_thread, args=(process.stdout, q, "stdout"), daemon=True),
            threading.Thread(target=self._reader_thread, args=(process.stderr, q, "stderr"), daemon=True),
        ]

        for t in threads:
            t.start()

        start = time.time()

        pbar = None
        if show_progress:
            total = expected_duration if expected_duration else 100
            pbar = tqdm(
                total=total,
                desc="Process running",
                unit="s" if expected_duration else "%",
                dynamic_ncols=True,
            )

        last_progress = 0.0

        while process.poll() is None or not q.empty():
            try:
                source, line = q.get(timeout=0.1)
                print(line, end="")

                if source == "stdout":
                    stdout_buffer.append(line)
                else:
                    stderr_buffer.append(line)

            except Empty:
                pass

            if pbar:
                elapsed = time.time() - start
                if expected_duration:
                    progress_now = min(elapsed, expected_duration)
                    delta = progress_now - last_progress
                    if delta > 0:
                        pbar.update(delta)
                        last_progress = progress_now
                else:
                    # Spinner-artiger Fake-Fortschritt bis max 95%
                    target = min(95, int(elapsed * 3) + 1)
                    delta = target - last_progress
                    if delta > 0:
                        pbar.update(delta)
                        last_progress = target

        for t in threads:
            t.join(timeout=0.2)

        returncode = process.wait()
        duration = time.time() - start

        if pbar:
            if expected_duration:
                remaining = expected_duration - last_progress
                if remaining > 0:
                    pbar.update(remaining)
            else:
                if last_progress < 100:
                    pbar.update(100 - last_progress)
            pbar.close()

        result = ProcessResult(
            returncode=returncode,
            stdout="".join(stdout_buffer),
            stderr="".join(stderr_buffer),
            duration=duration,
            command=command,
        )

        if check and returncode != 0:
            raise RuntimeError(
                f"Command failed with exit code {returncode}\n"
                f"stderr:\n{result.stderr}"
            )

        return result


# Komfortfunktion für direkte Nutzung ohne Klasse

def run_command(
    command: CommandType,
    cwd: Optional[Union[str, Path]] = None,
    env: Optional[dict[str, str]] = None,
    **kwargs,
) -> ProcessResult:
    runner = ProcessRunner(default_cwd=cwd)
    return runner.run(command=command, cwd=cwd, env=env, **kwargs)



### Nutzung der Funktionen ###

# 1- Einfacher Command als String
#
# from process_runner import run_command 
# result = run_command("ls -lah /")
# print(result.returncode)


# 2 - Command als Liste (beste Methode)
#
# from process_runner import run_command
# result = run_command(["uname", "-a"])
# print(result.stdout)


# 3 - Mit cwd (Arbeitsverzeichnis)
#
# result = run_command(
    # ["make", "-j8"],
    # cwd="/home/calvin/rootfs/build/busybox"
# )


# 4 - Mit env (Environment Variablen)
#
# result = run_command(
#     ["make"],
#     cwd="/build/busybox",
#     env={
#         "CC": "gcc",
#         "ARCH": "x86_64",
#         "CFLAGS": "-O2 -pipe"
#     }
# )


# 5 - Mit Fortschrittsanzeige + ETA
#
# result = run_command(
#     ["make", "-j8"],
#     cwd="/build/linux",
#     expected_duration=120
# )



