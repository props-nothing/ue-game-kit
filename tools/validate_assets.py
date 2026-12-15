"""Run UE DataValidation for a project. No editor or package changes are requested."""
import argparse
from pathlib import Path
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("editor",type=Path,help="Full path to UnrealEditor-Cmd executable")
    parser.add_argument("project",type=Path)
    parser.add_argument("--timeout",type=int,default=900,help="Seconds to wait for the commandlet")
    parser.add_argument("--dry-run",action="store_true")
    args = parser.parse_args()
    project = args.project.resolve()
    editor = args.editor.resolve()
    if project.suffix!=".uproject" or not project.is_file() or not editor.is_file():
        parser.error("Provide an existing commandlet executable and .uproject file")
    output=project.parent/"Saved/GameKit"/("validation-"+str(time.time_ns())+".log")
    cmd=[str(editor), str(project), "-run=DataValidation", "-unattended", "-nop4", "-stdout", "-nosplash"]
    print(cmd,flush=True)
    if args.dry_run:
        return 0
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("xb") as log:
        try:
            result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=args.timeout)
        except subprocess.TimeoutExpired:
            print("Validation timed out. Check", output, file=sys.stderr)
            return 124
    print("Commandlet exit",result.returncode,"| Review validation counts and errors in",output)
    return result.returncode


if __name__=="__main__":
    sys.exit(main())
