r"""Flash STM32 applications (cold boot) or Lighthouse V7 (warm boot) via Crazyradio.

PowerShell examples from the project root (replace cf2 with your model):
  .\build.bat cf2                  Build and package firmware
  python .\ota.py cf2 --dry-run    Check ZIP and BIN offline

For a real flash, close CFclient, remove propellers and disconnect motor power.
Put only the target in bootloader mode. Run one command and confirm the model:
  python .\ota.py cf2              Crazyflie 2.0 / 2.1
  python .\ota.py cf21bl           Crazyflie 2.1 Brushless
  python .\ota.py bolt             Crazyflie Bolt

Lighthouse only: start the Crazyflie normally with the deck attached.
  python .\ota.py lighthouse --dry-run
  python .\ota.py lighthouse --uri radio://0/80/2M/E7E7E7E7E7


Example usage:
（1）python .\ota.py bolt
    PS E:\4_RobotSTEM\rosmo\code\crazyflie_uart_position> python .\ota.py bolt
    Checked E:\4_RobotSTEM\rosmo\code\crazyflie_uart_position\output\bolt.zip: bolt-local-47b49de4897d.bin (299792 bytes)
    Close CFclient, remove propellers and disconnect motor power.
    Put only the matching aircraft in bootloader mode. The radio cannot confirm the model.
    Type bolt to flash: bolt
    Restart the Crazyflie you want to bootload in the next
    10 seconds ...
    Found manifest version: 2
    nRF51 has: sd-s110 and requires None and upgrade provides None. Current bootloader version is [None] and upgrade provides [None]
    No need to flash nRF soft device
    Flashing 1 of 1 to stm32 (fw): 299791 bytes (293 pages) ..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10..........10...3

    cfloader finished. Check that the aircraft restarted in firmware mode.
    PS E:\4_RobotSTEM\rosmo\code\crazyflie_uart_position> 

（2）python .\ota.py lighthouse
    PS E:\4_RobotSTEM\rosmo\code\crazyflie_uart_position> python .\ota.py lighthouse
    Checked E:\4_RobotSTEM\rosmo\code\crazyflie_uart_position\output\lighthouse-v7-only.zip: lighthouse.bin (104092 bytes)
    Close CFclient, remove propellers and disconnect motor power.
    Lighthouse V7 only at radio://0/80/2M/E7E7E7E7E7. Verify the URI and start normally, NOT in cold boot mode.
    Type lighthouse to flash: lighthouse 
    Reset to bootloader mode ...
    Found manifest version: 2
    nRF51 has: sd-s110 and requires None and upgrade provides None. Current bootloader version is [None] and upgrade provides [None]
    No need to flash nRF soft device
    Could not save cache, no writable directory
    Could not save cache, no writable directory
    | 0% Writing to bcLighthouse4 deck memory
    / 1% Writing to bcLighthouse4 deck memory
    - 2% Writing to bcLighthouse4 deck memory
    \ 3% Writing to bcLighthouse4 deck memory
    | 4% Writing to bcLighthouse4 deck memory
    / 5% Writing to bcLighthouse4 deck memory
    - 6% Writing to bcLighthouse4 deck memory
    \ 7% Writing to bcLighthouse4 deck memory
    | 8% Writing to bcLighthouse4 deck memory
    / 9% Writing to bcLighthouse4 deck memory
    - 10% Writing to bcLighthouse4 deck memory
    \ 11% Writing to bcLighthouse4 deck memory
    | 12% Writing to bcLighthouse4 deck memory
    / 13% Writing to bcLighthouse4 deck memory
    - 14% Writing to bcLighthouse4 deck memory
    \ 15% Writing to bcLighthouse4 deck memory
    | 16% Writing to bcLighthouse4 deck memory
    / 17% Writing to bcLighthouse4 deck memory
    - 18% Writing to bcLighthouse4 deck memory
    \ 19% Writing to bcLighthouse4 deck memory
    | 20% Writing to bcLighthouse4 deck memory
    / 21% Writing to bcLighthouse4 deck memory
    - 22% Writing to bcLighthouse4 deck memory
    \ 23% Writing to bcLighthouse4 deck memory
    | 24% Writing to bcLighthouse4 deck memory
    / 25% Writing to bcLighthouse4 deck memory
    - 26% Writing to bcLighthouse4 deck memory
    \ 27% Writing to bcLighthouse4 deck memory
    | 28% Writing to bcLighthouse4 deck memory
    / 29% Writing to bcLighthouse4 deck memory
    - 30% Writing to bcLighthouse4 deck memory
    \ 31% Writing to bcLighthouse4 deck memory
    | 32% Writing to bcLighthouse4 deck memory
    / 33% Writing to bcLighthouse4 deck memory
    - 34% Writing to bcLighthouse4 deck memory
    \ 35% Writing to bcLighthouse4 deck memory
    | 36% Writing to bcLighthouse4 deck memory
    / 37% Writing to bcLighthouse4 deck memory
    - 38% Writing to bcLighthouse4 deck memory
    \ 39% Writing to bcLighthouse4 deck memory
    | 40% Writing to bcLighthouse4 deck memory
    / 41% Writing to bcLighthouse4 deck memory
    - 42% Writing to bcLighthouse4 deck memory
    \ 43% Writing to bcLighthouse4 deck memory
    | 44% Writing to bcLighthouse4 deck memory
    / 45% Writing to bcLighthouse4 deck memory
    - 46% Writing to bcLighthouse4 deck memory
    \ 47% Writing to bcLighthouse4 deck memory
    | 48% Writing to bcLighthouse4 deck memory
    / 49% Writing to bcLighthouse4 deck memory
    - 50% Writing to bcLighthouse4 deck memory
    \ 51% Writing to bcLighthouse4 deck memory
    | 52% Writing to bcLighthouse4 deck memory
    / 53% Writing to bcLighthouse4 deck memory
    - 54% Writing to bcLighthouse4 deck memory
    \ 55% Writing to bcLighthouse4 deck memory
    | 56% Writing to bcLighthouse4 deck memory
    / 57% Writing to bcLighthouse4 deck memory
    - 58% Writing to bcLighthouse4 deck memory
    \ 59% Writing to bcLighthouse4 deck memory
    | 60% Writing to bcLighthouse4 deck memory
    / 61% Writing to bcLighthouse4 deck memory
    - 62% Writing to bcLighthouse4 deck memory
    \ 63% Writing to bcLighthouse4 deck memory
    | 64% Writing to bcLighthouse4 deck memory
    / 65% Writing to bcLighthouse4 deck memory
    - 66% Writing to bcLighthouse4 deck memory
    \ 67% Writing to bcLighthouse4 deck memory
    | 68% Writing to bcLighthouse4 deck memory
    / 69% Writing to bcLighthouse4 deck memory
    - 70% Writing to bcLighthouse4 deck memory
    \ 71% Writing to bcLighthouse4 deck memory
    | 72% Writing to bcLighthouse4 deck memory
    / 73% Writing to bcLighthouse4 deck memory
    - 74% Writing to bcLighthouse4 deck memory
    \ 75% Writing to bcLighthouse4 deck memory
    | 76% Writing to bcLighthouse4 deck memory
    / 77% Writing to bcLighthouse4 deck memory
    - 78% Writing to bcLighthouse4 deck memory
    \ 79% Writing to bcLighthouse4 deck memory
    | 80% Writing to bcLighthouse4 deck memory
    / 81% Writing to bcLighthouse4 deck memory
    - 82% Writing to bcLighthouse4 deck memory
    \ 83% Writing to bcLighthouse4 deck memory
    | 84% Writing to bcLighthouse4 deck memory
    / 85% Writing to bcLighthouse4 deck memory
    - 86% Writing to bcLighthouse4 deck memory
    \ 87% Writing to bcLighthouse4 deck memory
    | 88% Writing to bcLighthouse4 deck memory
    / 89% Writing to bcLighthouse4 deck memory
    - 90% Writing to bcLighthouse4 deck memory
    \ 91% Writing to bcLighthouse4 deck memory
    | 92% Writing to bcLighthouse4 deck memory
    / 93% Writing to bcLighthouse4 deck memory
    - 94% Writing to bcLighthouse4 deck memory
    \ 95% Writing to bcLighthouse4 deck memory
    | 96% Writing to bcLighthouse4 deck memory
    / 97% Writing to bcLighthouse4 deck memory
    - 98% Writing to bcLighthouse4 deck memory
    \ 99% Writing to bcLighthouse4 deck memory
    | 100% Writing to bcLighthouse4 deck memory
    Could not save cache, no writable directory
    Could not save cache, no writable directory

    cfloader finished. Check for skipped decks and verify in CFclient: LHFL: Bitstream CRC32: 563A0D3E [PASS]
    PS E:\4_RobotSTEM\rosmo\code\crazyflie_uart_position> 
"""

import argparse
import json
import re
import shutil
import subprocess
import zlib
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

from package_ota import OUTPUT, PLATFORMS, check_application

DEFAULT_URI = "radio://0/80/2M/E7E7E7E7E7"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("platform", choices=(*PLATFORMS, "lighthouse"))
    parser.add_argument("--uri", help=f"Lighthouse radio URI (default: {DEFAULT_URI})")
    parser.add_argument("--dry-run", action="store_true", help="Check ZIP without accessing hardware")
    args = parser.parse_args()
    lighthouse = args.platform == "lighthouse"
    if lighthouse:
        uri = args.uri if args.uri is not None else DEFAULT_URI
        if not re.fullmatch(r"radio://[0-9]+/(?:[0-9]{1,2}|1[01][0-9]|12[0-5])/(?:250K|1M|2M)/[0-9a-fA-F]{10}", uri):
            parser.error(f"Expected a full radio URI, e.g. {DEFAULT_URI}")
        source = OUTPUT / "lighthouse-v7-only.zip"
        boot = ["--warm-boot", uri]
        target = "deck-bcLighthouse4-fw"
    else:
        if args.uri is not None:
            parser.error("--uri is only supported for lighthouse.")
        source = OUTPUT / f"{args.platform}.zip"
        boot = ["--cold-boot"]
        target = "stm32-fw"
    try:
        package = source.read_bytes()
        with ZipFile(BytesIO(package)) as archive:
            manifest = json.loads(archive.read("manifest.json"))
            platform = "cf2" if lighthouse else args.platform
            if manifest["fw_platform"] != platform or not isinstance(manifest["files"], dict) or len(manifest["files"]) != 1:
                parser.error("Expected a single firmware image for the selected model.")
            name, entry = next(iter(manifest["files"].items()))
            image = (entry["platform"], entry["target"], entry["type"])
            if lighthouse:
                if (image != ("deck", "bcLighthouse4", "fw") or name != "lighthouse.bin"
                        or sorted(archive.namelist()) != ["lighthouse.bin", "manifest.json"]):
                    parser.error("Expected a Lighthouse-only package for bcLighthouse4.")
                data = archive.read(name)
                if len(data) != 104092 or zlib.crc32(data) != 0x563A0D3E:
                    parser.error("Expected Lighthouse V7: 104092 bytes, CRC32 563A0D3E.")
            else:
                if image != ("cf2", "stm32", "fw"):
                    parser.error("Only STM32 application firmware is supported.")
                data = archive.read(name)
                check_application(data)
                if data != source.with_suffix(".bin").read_bytes():
                    parser.error("ZIP and BIN differ. Rebuild before flashing.")
    except (OSError, BadZipFile, KeyError, ValueError, TypeError) as error:
        hint = "Restore the Lighthouse-only V7 ZIP." if lighthouse else f"Run build.bat {args.platform}."
        parser.error(f"Cannot validate {source}: {error}. {hint}")

    print(f"Checked {source}: {name} ({len(data)} bytes)")
    if args.dry_run:
        print(f'cfloader {" ".join(boot)} flash "{source}" {target}')
        return
    loader = shutil.which("cfloader")
    if not loader:
        parser.error("cfloader not found. Install cfclient and add its Scripts directory to PATH.")
    print("Close CFclient, remove propellers and disconnect motor power.")
    if lighthouse:
        print(f"Lighthouse V7 only at {uri}. Verify the URI and start normally, NOT in cold boot mode.")
    else:
        print("Put only the matching aircraft in bootloader mode. The radio cannot confirm the model.")
    if input(f"Type {args.platform} to flash: ").strip() != args.platform:
        raise SystemExit("Cancelled. Nothing written.")
    with TemporaryDirectory() as tmp:
        # Flash the exact bytes checked before confirmation, even if a build runs meanwhile.
        snapshot = Path(tmp) / source.name
        snapshot.write_bytes(package)
        result = subprocess.run([loader, *boot, "flash", str(snapshot), target])
    if result.returncode:
        raise SystemExit(f"OTA failed (cfloader exit code {result.returncode}). Check Crazyradio and bootloader mode.")
    if lighthouse:
        print("cfloader finished. Check for skipped decks and verify in CFclient: LHFL: Bitstream CRC32: 563A0D3E [PASS]")
    else:
        print("cfloader finished. Check that the aircraft restarted in firmware mode.")


if __name__ == "__main__":
    main()
