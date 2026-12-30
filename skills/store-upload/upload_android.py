"""Builds the Flutter app's appbundle and releases it on a Google Play track.

Usage (from the project):
  python3 ~/.claude/skills/store-upload/upload_android.py --notes NOTES_FILE
      [--track production] [--language en-US] [--rollout 1.0] [--no-build] [--skip-tests]

NOTES_FILE holds the release notes, plain text of at most 500 characters.
--rollout below 1.0 makes a staged rollout of that fraction of users.
--no-build uploads the appbundle already built at build/app/outputs/bundle/release/.
--skip-tests leaves out flutter analyze and flutter test, which otherwise run first and
stop the upload when one fails, also with --no-build.
The bundle is signed by the project's own Gradle signing config (android/key.properties).
"""

import argparse
import re
import sys
import time
from pathlib import Path

import jwt
import requests

sys.path.insert(0, str(Path(__file__).parent))
from common import (  # noqa: E402
    add_skip_tests, check_build_number, credential_fields, fail, project_root, record_upload, run, run_tests, version,
)

STORE = "google-play"
API = "https://androidpublisher.googleapis.com/androidpublisher/v3/applications"
UPLOAD_API = "https://androidpublisher.googleapis.com/upload/androidpublisher/v3/applications"
SCOPE = "https://www.googleapis.com/auth/androidpublisher"
BUNDLE = "build/app/outputs/bundle/release/app-release.aab"
NOTES_LIMIT = 500
# Play refuses to send an API commit for review while the app is under a policy rejection.
NOT_SENT_FOR_REVIEW = "changesNotSentForReview"


def package_name(app: Path) -> str:
    for gradle in ("android/app/build.gradle", "android/app/build.gradle.kts"):
        path = app / gradle
        if path.exists():
            match = re.search(r"applicationId\s*=?\s*[\"']([^\"']+)[\"']", path.read_text())
            if match:
                return match.group(1)
    fail("no applicationId in android/app/build.gradle(.kts)")


def session() -> requests.Session:
    account = credential_fields(f"{STORE}.json", ["client_email", "private_key", "token_uri"])
    now = int(time.time())
    assertion = jwt.encode({"iss": account["client_email"], "scope": SCOPE, "aud": account["token_uri"],
                            "iat": now, "exp": now + 3600}, account["private_key"], algorithm="RS256")
    token = requests.post(account["token_uri"], data={
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": assertion})
    s = requests.Session()
    s.headers["Authorization"] = "Bearer " + call(token, "Google sign-in")["access_token"]
    return s


def call(response: requests.Response, what: str) -> dict:
    if not response.ok:
        fail(f"{what}: {response.status_code} {response.text[:600]}")
    return response.json() if response.text else {}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--notes", required=True, type=Path)
    parser.add_argument("--track", default="production")
    parser.add_argument("--language", default="en-US")
    parser.add_argument("--rollout", type=float, default=1.0)
    parser.add_argument("--no-build", action="store_true")
    add_skip_tests(parser)
    args = parser.parse_args()

    app = project_root()
    name, build = version(app)
    check_build_number(STORE, build)
    notes = args.notes.read_text().strip()
    if not notes or len(notes) > NOTES_LIMIT:
        fail(f"release notes must be 1-{NOTES_LIMIT} characters, got {len(notes)}")
    if not 0 < args.rollout <= 1:
        fail("--rollout must be above 0 and at most 1")
    package = package_name(app)
    s = session()
    base = f"{API}/{package}"

    edit = call(s.post(f"{base}/edits"), "open edit")["id"]
    try:
        uploaded = call(s.get(f"{base}/edits/{edit}/bundles"), "list bundles").get("bundles", [])
        highest = max((b["versionCode"] for b in uploaded), default=0)
        if build <= highest:
            fail(f"build number {build} is not above the highest on Google Play ({highest}); bump pubspec.yaml first")

        untested = run_tests(app, args.skip_tests)
        if not args.no_build:
            script = app / "build_android"
            run([str(script)] if script.exists() else ["flutter", "build", "appbundle"], app)
        bundle = app / BUNDLE
        if not bundle.exists():
            fail(f"no appbundle at {bundle}")

        print(f"uploading {name} ({build}) of {package}, {bundle.stat().st_size // 2**20} MB", flush=True)
        with bundle.open("rb") as f:
            got = call(s.post(f"{UPLOAD_API}/{package}/edits/{edit}/bundles", params={"uploadType": "media"},
                              headers={"Content-Type": "application/octet-stream"}, data=f, timeout=1800),
                       "upload bundle")
        if got["versionCode"] != build:
            fail(f"Play read versionCode {got['versionCode']} from the bundle, not {build}")

        release = {"name": f"{build} ({name})", "versionCodes": [str(build)],
                   "releaseNotes": [{"language": args.language, "text": notes}]}
        if args.rollout < 1:
            release.update(status="inProgress", userFraction=args.rollout)
        else:
            release["status"] = "completed"
        call(s.put(f"{base}/edits/{edit}/tracks/{args.track}", json={"track": args.track, "releases": [release]}),
             f"set the {args.track} track")

        committed = s.post(f"{base}/edits/{edit}:commit")
        sent_for_review = True
        if not committed.ok and NOT_SENT_FOR_REVIEW in committed.text:
            committed = s.post(f"{base}/edits/{edit}:commit", params={NOT_SENT_FOR_REVIEW: "true"})
            sent_for_review = False
        call(committed, "commit edit")
        edit = None
    finally:
        if edit:
            s.delete(f"{base}/edits/{edit}")

    record_upload(STORE, name, build)
    print(f"released {name} ({build}) on the {args.track} track")
    if not sent_for_review:
        print("NOT sent for review: Play Console → Publishing overview → Submit changes for review (check what else it sends first)")
    if untested:
        print(untested)


if __name__ == "__main__":
    main()
