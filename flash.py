r"""Flash a Crazyflie STM32F405 application over SWD at 0x08004000.

Run from the project root with Python 3. Use cf2, cf21bl or bolt.
flash.bat forwards the same arguments to this script.

  .\build.bat bolt                          Build output\bolt.bin
  python .\flash.py stlink bolt --dry-run   Check the BIN without hardware
  python .\flash.py jlink bolt --dry-run    Preview J-Link commands offline

For a real write, connect only the matching board with a 16 KiB bootloader.
Remove propellers and disconnect motor power. Type the model when prompted.

  python .\flash.py stlink bolt   Requires STM32_Programmer_CLI.exe on PATH
  python .\flash.py jlink bolt    Requires JLink.exe on PATH

The script verifies the application and compares sector 0 before and after.
"""

import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from package_ota import APP_START, OUTPUT, PLATFORMS, check_application

BOOT_START = 0x08000000
BOOT_SIZE = APP_START - BOOT_START


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("probe", choices=("stlink", "jlink"))
    parser.add_argument("platform", choices=PLATFORMS)
    parser.add_argument("--dry-run", action="store_true", help="Check BIN without accessing hardware")
    args = parser.parse_args()
    source = OUTPUT / f"{args.platform}.bin"
    data = source.read_bytes()
    check_application(data)
    print(f"{args.probe}: {source} ({len(data)} bytes), 0x{APP_START:08X}-0x{APP_START+len(data)-1:08X}")
    if args.probe == "stlink":
        tool = "STM32_Programmer_CLI.exe"
        # CubeProgrammer's BIN download erases only the sectors spanned by the image.
        command = ["-c", "port=SWD", "-halt",
                   "-u", hex(BOOT_START), hex(BOOT_SIZE), "before.bin",
                   "-w", "app.bin", hex(APP_START), "-v",
                   "-u", hex(BOOT_START), hex(BOOT_SIZE), "after.bin", "-rst"]
    else:
        tool = "JLink.exe"
        command = ["-Device", "STM32F405RG", "-If", "SWD", "-Speed", "1000",
                   "-NoGui", "1", "-ExitOnError", "1", "-CommanderScript", "app.jlink"]
        script = (
            "connect\nr\nh\n"
            f"savebin before.bin, {BOOT_START:#x}, {BOOT_SIZE:#x}\n"
            f"loadfile app.bin, {APP_START:#x}\n"
            f"verifybin app.bin, {APP_START:#x}\n"
            f"savebin after.bin, {BOOT_START:#x}, {BOOT_SIZE:#x}\n"
            "r\ng\nexit\n"
        )
    if args.dry_run:
        print(tool, *command)
        if args.probe == "jlink":
            print(script)
        return
    executable = shutil.which(tool)
    if not executable:
        parser.error(f"{tool} not found. Install it and add its directory to PATH.")
    print("Connect only the matching STM32F405 board. Remove propellers and disconnect motor power.")
    if input(f"Type {args.platform} to flash this board: ").strip() != args.platform:
        raise SystemExit("Cancelled. Nothing written.")
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "app.bin").write_bytes(data)
        if args.probe == "jlink":
            (work / "app.jlink").write_text(script, encoding="ascii")
        subprocess.run([executable, *command], cwd=work, check=True)
        before = (work / "before.bin").read_bytes()
        after = (work / "after.bin").read_bytes()
        if len(before) != BOOT_SIZE or before != after:
            raise SystemExit("Bootloader comparison failed. Do not operate the aircraft.")
    print("Application verified. Bootloader region unchanged.")


if __name__ == "__main__":
    main()
