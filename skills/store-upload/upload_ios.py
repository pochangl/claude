"""Builds the Flutter app for iOS and uploads it to App Store Connect: the .ipa
`flutter build ipa` signed, when it could, else the archive signed in the cloud.

Usage (from the project): python3 ~/.claude/skills/store-upload/upload_ios.py [--ipa FILE | --check] [--skip-tests]
  --ipa    upload a signed .ipa already built for this pubspec version, without building
  --check  sign the last archive without uploading, to test the signing setup
  --skip-tests  leave out flutter analyze and flutter test, which otherwise run first and stop
                the upload when one fails, also with --ipa
"""

import argparse
import plistlib
import re
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import (  # noqa: E402
    add_skip_tests, check_build_number, credential, credential_fields, fail, project_root, record_upload, run, run_tests,
    version,
)

STORE = "app-store-connect"
ARCHIVE = "build/ios/archive/Runner.xcarchive"


def team_id(app: Path) -> str:
    project = (app / "ios/Runner.xcodeproj/project.pbxproj").read_text()
    teams = set(re.findall(r"DEVELOPMENT_TEAM = (\w+);", project))
    if len(teams) != 1:
        fail(f"expected one DEVELOPMENT_TEAM in ios/Runner.xcodeproj, found {sorted(teams) or 'none'}")
    return teams.pop()


def api_key() -> tuple[Path, dict]:
    return (credential(f"{STORE}.p8", "App Store Connect API private key"),
            credential_fields(f"{STORE}.json", ["key_id", "issuer_id"]))


def has_distribution_identity(team: str) -> bool:
    identities = subprocess.run(["security", "find-identity", "-v", "-p", "codesigning"],
                                capture_output=True, text=True).stdout
    return any("Apple Distribution" in line and f"({team})" in line for line in identities.splitlines())


def upload_ipa(ipa: Path, key: Path, ids: dict, app: Path) -> bool:
    """Uploads a signed .ipa; needs only an upload-capable API key."""
    print(f"$ xcrun altool --upload-app {ipa.name} (API key auth)", flush=True)
    return subprocess.run([
        "xcrun", "altool", "--upload-app", "-f", str(ipa), "-t", "ios",
        "--apiKey", ids["key_id"], "--apiIssuer", ids["issuer_id"], "--p8-file-path", str(key),
    ], cwd=app).returncode == 0


def export_and_upload(archive: Path, team: str, key: Path, ids: dict, app: Path, upload: bool = True) -> bool:
    """Signs the archive (with this Mac's Apple Distribution certificate if it has one,
    else in the cloud) and uploads it, or with upload off only signs it; cloud signing
    needs the API key's role to be Admin."""
    with tempfile.TemporaryDirectory() as tmp:
        options = Path(tmp) / "ExportOptions.plist"
        options.write_bytes(plistlib.dumps({
            "method": "app-store-connect",
            "destination": "upload" if upload else "export",
            "teamID": team,
            "signingStyle": "automatic",
            # A distribution certificate in this Mac's keychain signs locally; without
            # one, Xcode signs in the cloud.
            **({"signingCertificate": "Apple Distribution"} if has_distribution_identity(team) else {}),
            "uploadSymbols": True,
            "manageAppVersionAndBuildNumber": False,
        }))
        print(f"$ xcodebuild -exportArchive (destination {'upload' if upload else 'export'}, API key auth)", flush=True)
        return subprocess.run([
            "xcodebuild", "-exportArchive",
            "-archivePath", str(archive),
            "-exportOptionsPlist", str(options),
            "-exportPath", str(Path(tmp) / "export"),
            "-allowProvisioningUpdates",
            "-authenticationKeyPath", str(key),
            "-authenticationKeyID", ids["key_id"],
            "-authenticationKeyIssuerID", ids["issuer_id"],
        ], cwd=app).returncode == 0


def ipa_version(ipa: Path) -> tuple[str, int]:
    with zipfile.ZipFile(ipa) as archive:
        plist = next(n for n in archive.namelist() if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", n))
        info = plistlib.loads(archive.read(plist))
    return info["CFBundleShortVersionString"], int(info["CFBundleVersion"])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ipa", type=Path, help="a signed .ipa of this version to upload without building")
    parser.add_argument("--check", action="store_true",
                        help="sign the last archive without uploading, to test the signing setup")
    add_skip_tests(parser)
    args = parser.parse_args()
    app = project_root()
    if args.check:
        key, ids = api_key()
        archive = app / ARCHIVE
        if not archive.exists():
            fail(f"no archive at {archive}; build one first")
        if not export_and_upload(archive, team_id(app), key, ids, app, upload=False):
            fail("signing failed: a local Apple Distribution certificate needs profiles that include it; cloud signing needs an Admin key")
        print("signing works; uploads will need no Xcode account")
        return
    name, build = version(app)
    check_build_number(STORE, build)
    key, ids = api_key()
    team = team_id(app)
    print(f"uploading {name} ({build}) to App Store Connect, team {team}", flush=True)

    if args.ipa:
        ipa_name_build = ipa_version(args.ipa)
        if ipa_name_build != (name, build):
            fail(f"{args.ipa} is {ipa_name_build}, not {name} ({build}) from pubspec.yaml")
    untested = run_tests(app, args.skip_tests)

    if args.ipa:
        uploaded = upload_ipa(args.ipa.resolve(), key, ids, app)
    else:
        started = time.time()
        # Exports a signed .ipa too when this Mac can sign for distribution (Xcode signed in
        # to the team, or a distribution certificate); otherwise only the archive.
        run(["flutter", "build", "ipa"], app)
        archive = app / ARCHIVE
        if not archive.exists():
            fail(f"no archive at {archive}")
        fresh = [ipa for ipa in (app / "build/ios/ipa").glob("*.ipa") if ipa.stat().st_mtime >= started]
        if len(fresh) == 1:
            uploaded = upload_ipa(fresh[0], key, ids, app)
        else:
            uploaded = export_and_upload(archive, team, key, ids, app)
    if not uploaded:
        fail("upload failed (see the output above)")
    record_upload(STORE, name, build)
    print(f"uploaded {name} ({build}); it appears in TestFlight once App Store Connect has processed it")
    if untested:
        print(untested)


if __name__ == "__main__":
    main()
