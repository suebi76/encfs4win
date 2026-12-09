"""Integration regression: real Dokan enumeration, attributes and CopyFileW.

Creates a NEW disposable encrypted volume on an unused drive letter. Never
accepts an existing encrypted volume. Test directories are kept for inspection.
Requires Windows, Python 3 and installed Dokan 2.0.4.
"""
import argparse
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time


def run(args):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetLogicalDrives.restype = wintypes.DWORD
    kernel.CopyFileW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.BOOL]
    kernel.CopyFileW.restype = wintypes.BOOL
    drive = args.drive.upper().rstrip("\\")
    if len(drive) != 2 or drive[1] != ":" or not "A" <= drive[0] <= "Z":
        raise ValueError("--drive must be a drive letter such as K:")
    drive_mask = 1 << (ord(drive[0]) - ord("A"))
    if kernel.GetLogicalDrives() & drive_mask:
        raise RuntimeError(f"Refusing to use occupied drive {drive}")
    dokan = ctypes.WinDLL(str(args.dokan_dll), use_last_error=True)
    dokan.DokanInit.argtypes = []
    dokan.DokanInit.restype = None
    dokan.DokanShutdown.argtypes = []
    dokan.DokanShutdown.restype = None
    dokan.DokanRemoveMountPoint.argtypes = [wintypes.LPCWSTR]
    dokan.DokanRemoveMountPoint.restype = wintypes.BOOL
    dokan.DokanInit()
    work = Path(tempfile.mkdtemp(prefix="encfs-metadata-"))
    raw = work / "encrypted"
    raw.mkdir()
    mount = Path(drive + "\\")
    report = {"mode": args.mode, "binary": str(args.binary.resolve()),
              "work": str(work), "checks": []}
    process = None

    def check(condition, message):
        report["checks"].append({"check": message, "passed": bool(condition)})
        if not condition:
            raise AssertionError(message)

    def copy_file(source, destination):
        if not kernel.CopyFileW(str(source), str(destination), True):
            raise ctypes.WinError(ctypes.get_last_error())

    def mount_binary(binary, log):
        nonlocal process
        process = subprocess.Popen(
            [str(binary.resolve()), "-S", "-f", "--" + args.mode,
             str(raw), drive], stdin=subprocess.PIPE, stdout=log, stderr=log,
            cwd=work, creationflags=subprocess.CREATE_NO_WINDOW)
        # Only a synthetic password for the newly created test volume.
        process.stdin.write(b"encfs-regression-test-only\n" * 2)
        process.stdin.close()
        deadline = time.monotonic() + 40
        while not mount.is_dir():
            if process.poll() is not None:
                raise RuntimeError(f"EncFS exited: {(work / 'encfs.log').read_text(errors='replace')}")
            if time.monotonic() > deadline:
                raise TimeoutError("Test mount did not become available")
            time.sleep(0.2)

    def unmount_test_volume():
        if process is not None and process.poll() is None:
            if not dokan.DokanRemoveMountPoint(str(mount)):
                report["unmount_api_error"] = ctypes.get_last_error()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.terminate()
                process.wait(timeout=10)
        # Dokan can finish process shutdown before removing the drive letter.
        # Avoid querying a half-detached filesystem or racing a second mount.
        deadline = time.monotonic() + 45
        while kernel.GetLogicalDrives() & drive_mask:
            if time.monotonic() > deadline:
                raise TimeoutError("Dokan did not remove the test drive letter")
            time.sleep(0.1)

    try:
        with (work / "encfs.log").open("wb") as log:
            mount_binary(args.creator_binary or args.binary, log)
            samples = {"empty.bin": b"", "small.bin": b"a",
                       "block.bin": bytes(range(256)) * 4,
                       "gr\u00f6\u00dfe mit Leerzeichen.bin": b"filename test",
                       "large.bin": bytes(range(256)) * 4097}
            expected_time = 1700000000
            for name, data in samples.items():
                (mount / name).write_bytes(data)
                os.utime(mount / name, (expected_time, expected_time))
            (mount / "nested").mkdir()
            (mount / "nested" / "child.bin").write_bytes(b"nested data")
            if args.creator_binary:
                unmount_test_volume()
                check(not (kernel.GetLogicalDrives() & drive_mask), "Unmount original creator before upgrade")
                report["creator_binary"] = str(args.creator_binary.resolve())
                mount_binary(args.binary, log)
            with os.scandir(mount) as entries:
                listed = {entry.name: (entry.stat(), entry.is_dir()) for entry in entries}
            report["observed"] = {
                name: {"listed_size": listed[name][0].st_size,
                       "direct_size": os.stat(mount / name).st_size,
                       "expected_size": len(data),
                       "listed_mtime": listed[name][0].st_mtime}
                for name, data in samples.items()}

            if args.expect_broken:
                check(any(listed[name][0].st_size != len(data)
                          for name, data in samples.items()),
                      "Original directory-size defect reproduced")
                for name, data in samples.items():
                    check(os.stat(mount / name).st_size == len(data),
                          f"Original direct size still correct: {name}")
                    check((mount / name).read_bytes() == data,
                          f"Original content still readable: {name}")
                report["result"] = "expected defect reproduced"
                return report

            for name, data in samples.items():
                entry_stat, is_directory = listed[name]
                direct = os.stat(mount / name)
                check(entry_stat.st_size == direct.st_size == len(data),
                      f"Listed/direct/expected size: {name}")
                check(abs(entry_stat.st_mtime - expected_time) <= 2 and
                      abs(entry_stat.st_mtime - direct.st_mtime) <= 2,
                      f"Listed/direct/expected timestamp: {name}")
                check(not is_directory, f"Regular file type: {name}")
                destination = work / name
                copy_file(mount / name, destination)
                check(hashlib.sha256(destination.read_bytes()).digest() ==
                      hashlib.sha256(data).digest(), f"CopyFileW out and hash: {name}")
                copy_file(destination, mount / ("copy-" + name))
                check((mount / ("copy-" + name)).read_bytes() == data,
                      f"CopyFileW in and contents: {name}")
            check(listed["nested"][1], "Listed directory type")
            with os.scandir(mount / "nested") as entries:
                child = next(entries)
                check(child.stat().st_size == len(b"nested data"), "Nested listing size")
            target = mount / "small.bin"
            with target.open("r+b") as stream:
                stream.write(b"overwrite")
                stream.truncate(3)
            target.rename(mount / "renamed.bin")
            with os.scandir(mount) as entries:
                changed = {entry.name: entry.stat().st_size for entry in entries}
            check(changed["renamed.bin"] == 3 and "small.bin" not in changed,
                  "Enumeration after overwrite, truncate and rename")
            check((mount / "renamed.bin").read_bytes() == b"ove", "Mutated content")
            (mount / "renamed.bin").unlink()
            check(not (mount / "renamed.bin").exists(), "Delete file")
            report["result"] = "passed"
            return report
    except Exception as error:
        report["result"] = "failed"
        report["error"] = str(error)
        raise
    finally:
        if process is not None:
            # Unmount only this test process's volume, never another mount.
            unmount_test_volume()
            report["mount_removed"] = not (kernel.GetLogicalDrives() & drive_mask)
        (work / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        dokan.DokanShutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--creator-binary", type=Path,
                        help="Create the new test volume with an older binary, then remount with --binary")
    parser.add_argument("--drive", required=True)
    parser.add_argument("--mode", choices=["standard", "paranoia"], default="standard")
    sdk = Path(os.environ["ProgramFiles"]) / "Dokan/Dokan Library-2.0.4"
    parser.add_argument("--dokan-dll", type=Path,
                        default=sdk / ("x86/dokan2.dll" if ctypes.sizeof(ctypes.c_void_p) == 4 else "dokan2.dll"))
    parser.add_argument("--expect-broken", action="store_true")
    run(parser.parse_args())
