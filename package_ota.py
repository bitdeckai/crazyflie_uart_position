"""Package a local Crazyflie application using the official release template."""

import argparse
import hashlib
import json
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
PLATFORMS = ("cf2", "cf21bl", "bolt")
APP_START = 0x08004000
FLASH_END = 0x08100000


def check_application(data: bytes) -> None:
    if not 0x188 <= len(data) <= FLASH_END - APP_START:
        raise ValueError("Invalid STM32F405 application size")
    stack, reset = struct.unpack_from("<II", data)
    if not 0x20000000 < stack <= 0x20020000:
        raise ValueError("Initial stack pointer is outside STM32F405 SRAM")
    if not (reset & 1 and APP_START + 0x188 <= reset < APP_START + len(data)):
        raise ValueError("Invalid reset vector for a 0x08004000 application")


def package(platform: str) -> None:
    build = ROOT / "crazyflie-firmware" / "build"
    if f"CONFIG_PLATFORM_{platform.upper()}=y" not in (build / ".config").read_text().splitlines():
        raise ValueError(f"Build configuration does not match {platform}")
    data = (build / f"{platform}.bin").read_bytes()
    check_application(data)
    release = "local-" + hashlib.sha256(data).hexdigest()[:12]
    template = ROOT / "github" / "crazyflie-release" / "src" / "manifest_template.json"
    text = template.read_text(encoding="utf-8").replace("{{ platform }}", platform)
    text = text.replace("{{ crazyflie-release-version }}", release)
    manifest = json.loads(text.replace("{{ crazyflie-firmware-version }}", release))
    name = f"{platform}-{release}.bin"
    entry = manifest["files"][name]
    if (manifest["fw_platform"], entry["platform"], entry["target"], entry["type"]) != (
        platform, "cf2", "stm32", "fw"
    ):
        raise ValueError("Unexpected STM32 release template")
    manifest["files"] = {name: entry}

    with TemporaryDirectory(dir=OUTPUT) as tmp:
        binary = Path(tmp) / f"{platform}.bin"
        binary.write_bytes(data)
        archive = binary.with_suffix(".zip")
        with ZipFile(archive, "w") as package_file:
            package_file.writestr("manifest.json", json.dumps(manifest, indent=2))
            package_file.writestr(name, data)
        binary.replace(OUTPUT / binary.name)
        archive.replace(OUTPUT / archive.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=PLATFORMS)
    package(parser.parse_args().platform)
