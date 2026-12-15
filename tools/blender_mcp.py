"""Start a project-scoped Blender MCP subprocess. No listening socket or user startup file."""
import os
from pathlib import Path
import shutil
import subprocess
import sys


def find_blender():
    if os.getenv("BLENDER_BIN"):
        return os.environ["BLENDER_BIN"]
    found=shutil.which("blender")
    if found:
        return found
    choices=[Path("/Applications/Blender.app/Contents/MacOS/Blender"),
             *sorted(Path("C:/Program Files/Blender Foundation").glob("Blender */blender.exe"),reverse=True)]
    return next((str(p) for p in choices if p.is_file()),None)


def main():
    blender=find_blender()
    if not blender:
        raise SystemExit("Install Blender or set BLENDER_BIN to its executable")
    worker=Path(__file__).resolve().with_name("blender_worker.py")
    cmd=[blender,"--background","--factory-startup","--disable-autoexec","--python-exit-code","1",
         "--python",str(worker)]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        try:
            # Blender banners must stay off the MCP transport.
            for line in proc.stdout:
                if line.startswith(b"KIT_MCP:"):
                    sys.stdout.buffer.write(line[8:])
                    sys.stdout.buffer.flush()
                else:
                    sys.stderr.buffer.write(line)
        finally:
            if proc.poll() is None:
                try:
                    proc.wait(3)
                except subprocess.TimeoutExpired:
                    proc.kill()
    return proc.returncode


if __name__=="__main__":
    sys.exit(main())
