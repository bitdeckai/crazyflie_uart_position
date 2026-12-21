r"""Flash a local STM32 OTA package via Crazyradio in cold boot mode.

PowerShell examples from the project root (replace cf2 with your model):
  .\build.bat cf2                  Build and package firmware
  python .\ota.py cf2 --dry-run    Check ZIP and BIN offline

For a real flash, close CFclient, remove propellers and disconnect motor power.
Put only the target in bootloader mode. Run one command and confirm the model:
  python .\ota.py cf2              Crazyflie 2.0 / 2.1
  python .\ota.py cf21bl           Crazyflie 2.1 Brushless
  python .\ota.py bolt             Crazyflie Bolt
"""

import argparse
import json
import shutil
import subprocess
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from package_ota import OUTPUT, PLATFORMS, check_application


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("platform", choices=PLATFORMS)
    parser.add_argument("--dry-run", action="store_true", help="Check ZIP without accessing hardware")
    args = parser.parse_args()
    source = OUTPUT / f"{args.platform}.zip"
    try:
        package = source.read_bytes()
        with ZipFile(BytesIO(package)) as archive:
            manifest = json.loads(archive.read("manifest.json"))
            if manifest["fw_platform"] != args.platform or len(manifest["files"]) != 1:
                parser.error("Expected a single firmware image for the selected model.")
            name, entry = next(iter(manifest["files"].items()))
            if (entry["platform"], entry["target"], entry["type"]) != ("cf2", "stm32", "fw"):
                parser.error("Only STM32 application firmware is supported.")
            data = archive.read(name)
            check_application(data)
            if data != source.with_suffix(".bin").read_bytes():
                parser.error("ZIP and BIN differ. Rebuild before flashing.")
    except (OSError, BadZipFile, KeyError, ValueError, TypeError) as error:
        parser.error(f"Cannot validate {source}: {error}. Run build.bat {args.platform}.")

    print(f"Checked {source}: {name} ({len(data)} bytes)")
    if args.dry_run:
        print(f'cfloader --cold-boot flash "{source}" stm32-fw')
        return
    loader = shutil.which("cfloader")
    if not loader:
        parser.error("cfloader not found. Install cfclient and add its Scripts directory to PATH.")
    print("Close CFclient, remove propellers and disconnect motor power.")
    print("Put only the matching aircraft in bootloader mode. The radio cannot confirm the model.")
    if input(f"Type {args.platform} to flash: ").strip() != args.platform:
        raise SystemExit("Cancelled. Nothing written.")
    with TemporaryDirectory() as tmp:
        # Flash the exact bytes checked before confirmation, even if a build runs meanwhile.
        snapshot = Path(tmp) / source.name
        snapshot.write_bytes(package)
        result = subprocess.run([loader, "--cold-boot", "flash", str(snapshot), "stm32-fw"])
    if result.returncode:
        raise SystemExit(f"OTA failed (cfloader exit code {result.returncode}). Check Crazyradio and bootloader mode.")
    print("cfloader finished. Check that the aircraft restarted in firmware mode.")


if __name__ == "__main__":
    main()
