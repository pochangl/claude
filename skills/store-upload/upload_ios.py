"""Builds the Flutter app's iOS archive and uploads it to App Store Connect.

Usage (from the project): python3 ~/.claude/skills/store-upload/upload_ios.py
"""

import plistlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import check_build_number, credential, credential_fields, fail, project_root, record_upload, run, version  # noqa: E402

STORE = "app-store-connect"


def team_id(app: Path) -> str:
    project = (app / "ios/Runner.xcodeproj/project.pbxproj").read_text()
    teams = set(re.findall(r"DEVELOPMENT_TEAM = (\w+);", project))
    if len(teams) != 1:
        fail(f"expected one DEVELOPMENT_TEAM in ios/Runner.xcodeproj, found {sorted(teams) or 'none'}")
    return teams.pop()


def main() -> None:
    app = project_root()
    name, build = version(app)
    check_build_number(STORE, build)
    key = credential(f"{STORE}.p8", "App Store Connect API private key")
    ids = credential_fields(f"{STORE}.json", ["key_id", "issuer_id"])
    team = team_id(app)
    print(f"uploading {name} ({build}) to App Store Connect, team {team}", flush=True)

    # The archive; its own export needs a distribution certificate on this Mac and may fail, which is fine.
    run(["flutter", "build", "ipa"], app)
    archive = app / "build/ios/archive/Runner.xcarchive"
    if not archive.exists():
        fail(f"no archive at {archive}")

    with tempfile.TemporaryDirectory() as tmp:
        options = Path(tmp) / "ExportOptions.plist"
        options.write_bytes(plistlib.dumps({
            "method": "app-store-connect",
            "destination": "upload",
            "teamID": team,
            "signingStyle": "automatic",
            "uploadSymbols": True,
            "manageAppVersionAndBuildNumber": False,
        }))
        print("$ xcodebuild -exportArchive (destination upload, API key auth)", flush=True)
        result = subprocess.run([
            "xcodebuild", "-exportArchive",
            "-archivePath", str(archive),
            "-exportOptionsPlist", str(options),
            "-exportPath", str(Path(tmp) / "export"),
            "-allowProvisioningUpdates",
            "-authenticationKeyPath", str(key),
            "-authenticationKeyID", ids["key_id"],
            "-authenticationKeyIssuerID", ids["issuer_id"],
        ], cwd=app)
    if result.returncode != 0:
        fail("upload failed (see xcodebuild's output above)")
    record_upload(STORE, name, build)
    print(f"uploaded {name} ({build}); it appears in TestFlight once App Store Connect has processed it")


if __name__ == "__main__":
    main()
