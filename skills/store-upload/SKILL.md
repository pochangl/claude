---
name: store-upload
description: Build a Flutter app and upload it to App Store Connect (TestFlight), signing in with credentials from the project's .credentials/ folder (see the credentials skill). Google Play is planned, not built yet. Triggers on "upload to app store connect", "upload to testflight", "上傳 app store connect", "上傳 testflight", "upload to google play", "上傳 google play", "上傳到商店", "/store-upload".
---

# Store Upload

## Why

Uploading by hand means opening Xcode's Organizer and clicking through.
App Store Connect takes an API credential instead, so a build can go
up from the command line, with the credentials kept where the `credentials`
skill puts them: out of git and out of Claude's context.

## Credentials

In the project's `.credentials/` folder (the `credentials` skill: self-ignored,
denied to Claude; never open these files):

| File | What | Where it comes from |
|---|---|---|
| `app-store-connect.p8` | App Store Connect API private key | App Store Connect → Users and Access → Integrations → App Store Connect API; role **Admin** (cloud-managed distribution signing needs it); downloadable once |
| `app-store-connect.json` | `{"key_id": "...", "issuer_id": "..."}` | same page |
| `store-uploads.json` | the last build number uploaded per store | written by the scripts |

## Rules

- Follow the `credentials` skill's rules: never open these files; only the
  scripts read them, and they print no secret.
- The build number (`version: x.y.z+N` in `pubspec.yaml`) must be higher than
  the last one uploaded to that store. The scripts check this against
  `store-uploads.json` **before** building and stop if it is not. Do not bump the
  version yourself unless the user asks (a project's own version-bump rules
  still apply); say what is needed instead.
- Run the script from the project root as a background command (a build takes
  minutes), and report the result: version, store, and where it went.

## Steps

1. First time in a project: `bash ~/.claude/skills/credentials/init.sh
   app-store-connect.p8 app-store-connect.json`. It creates the folder
   and lists which files are still missing. Tell the user
   exactly which files to put there and stop until they say it is done.
2. App Store Connect / TestFlight:
   `python3 ~/.claude/skills/store-upload/upload_ios.py`
   — `flutter build ipa` (archive), then `xcodebuild -exportArchive` with
   `destination=upload` and the API key, which signs with a cloud-managed
   distribution certificate and uploads. The build shows in TestFlight after
   App Store Connect finishes processing (about 10–30 min).
3. Report with the project's commit-status line rules; a successful upload
   changes no tracked file.

## Google Play (planned)

Not built yet. When asked to upload to Google Play, say it is not supported
yet and offer to add it. The plan, so the pieces fit when it comes: the same
folder and naming (`google-play.json`, a service-account key invited in Play
Console with release rights; `upload-keystore.jks` + `upload-keystore.json`
for the upload key), an `upload_android.py` beside `upload_ios.py` using
`common.py`: `flutter build appbundle`, sign with the upload key, then the Play
Developer API (edit → upload bundle → track release → commit), recording the
build in `store-uploads.json` under `google-play`. It needs a machine with a
JDK and the Android SDK.
