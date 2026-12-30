---
name: store-upload
description: Build a Flutter app and upload it to App Store Connect (TestFlight) or release it on a Google Play track, signing in with credentials from the project's .credentials/ folder (see the credentials skill). Triggers on "upload to app store connect", "upload to testflight", "上傳 app store connect", "上傳 testflight", "upload to google play", "上傳 google play", "上傳到商店", "/store-upload".
---

# Store Upload

## Why

Uploading by hand means opening Xcode's Organizer or Play Console and
clicking through. Both stores take an API credential instead, so a build can
go up from the command line, with the credentials kept where the `credentials`
skill puts them: out of git and out of Claude's context.

## Credentials

In the project's `.credentials/` folder (the `credentials` skill: self-ignored,
denied to Claude; never open these files):

| File | What | Where it comes from |
|---|---|---|
| `app-store-connect.p8` | App Store Connect API private key | App Store Connect → Users and Access → Integrations → App Store Connect API; role App Manager is enough when this Mac can sign for distribution, **Admin** when the upload must sign in the cloud; downloadable once |
| `app-store-connect.json` | `{"key_id": "...", "issuer_id": "..."}` | same page |
| `google-play.json` | Google Play service-account key (JSON) | Google Cloud Console → IAM → Service accounts → Keys → Add key (JSON); then Play Console → Users and permissions → invite the service account's email with, on the app, **Release to production…** (or **Release apps to testing tracks** for testing tracks only) |
| `store-uploads.json` | the last build number uploaded per store | written by the scripts |

The Android bundle is signed by the project's own Gradle signing config
(`android/key.properties` and its keystore), not by a file in `.credentials/`.

## Rules

- Follow the `credentials` skill's rules: never open these files; only the
  scripts read them, and they print no secret.
- The build number (`version: x.y.z+N` in `pubspec.yaml`) must be higher than
  the last one uploaded to that store. The scripts check this against
  `store-uploads.json` **before** building and stop if it is not. Do not bump the
  version yourself unless the user asks (a project's own version-bump rules
  still apply); say what is needed instead.
- The tests run before every upload: after the build-number check and before the
  build, both scripts run `flutter analyze` (errors and warnings stop it, infos
  do not) and `flutter test`. One fails: nothing is built or uploaded; report the
  failure. They also run with `--ipa` and `--no-build`, as they check the commit.
  A project without a `test/` folder is only analyzed.
- `--skip-tests` leaves both out. Use it **only when the user says in the current
  message to skip the tests**, never on your own because of time or a failing
  test. The script's last line then says NOT TESTED; say so in the report too.
- Run the script from the project root as a background command (the tests
  and a build take minutes), and report the result: version, store, where it went,
  and whether it was tested.

## Steps

1. First time in a project: `bash ~/.claude/skills/credentials/init.sh
   app-store-connect.p8 app-store-connect.json google-play.json` (only the
   stores in use). It creates the folder
   and lists which files are still missing. Tell the user
   exactly which files to put there and stop until they say it is done.
2. App Store Connect / TestFlight:
   `python3 ~/.claude/skills/store-upload/upload_ios.py [--skip-tests]`
   — `flutter build ipa`. When that also exported a signed `.ipa` (this Mac
   can sign for distribution: Xcode signed in to the team, or a distribution
   certificate in the keychain), the script uploads it with `xcrun altool`
   and the API key, which needs no more than an upload role. Otherwise it
   runs `xcodebuild -exportArchive` with `destination=upload` and the API
   key, which signs with a cloud-managed distribution certificate and needs
   the key's role to be **Admin** (`Cloud signing permission error` means it
   is not). The build shows in TestFlight after App Store Connect finishes
   processing (about 10–30 min).
   `--ipa <file>` uploads a signed `.ipa` already built for the current
   `pubspec.yaml` version (checked against the ipa's own Info.plist) without
   building — for when the build exported one but a later step failed.
   `flutter build ipa` exports only while Xcode can reach the team's account;
   `No Accounts` from it means it could not, and the upload then needs the
   Admin key or Xcode signed in again.
3. Google Play: write the release notes first (below), then
   `python3 ~/.claude/skills/store-upload/upload_android.py --notes <file>
   [--track production] [--language en-US] [--rollout 1.0] [--no-build] [--skip-tests]`
   — builds with the project's `./build_android` if it has one, else
   `flutter build appbundle`; checks the build number against both
   `store-uploads.json` and the highest versionCode already on Play; then
   through the Play Developer API opens an edit, uploads the bundle, sets the
   track's release (`completed`, or `inProgress` at `--rollout` below 1) and
   commits. `--no-build` uploads a bundle already built from the current commit.
   Ask the user the track and rollout before the build when they did not say.
4. Report with the project's commit-status line rules; a successful upload
   changes no tracked file.

## Google Play release notes

Write them with the `release-notes` skill, in the app's UI language, at most
500 characters, without its markdown header line. The range starts at the
**most recent release Google approved** on that track (`release-notes` step 1
says why). The API cannot tell approved from rejected (a rejected release
still reads `completed`); look in Play Console → the app → Test and release →
the track → **Releases** tab, where each release reads "Available on Google
Play" or "Update rejected". Find that version's bump commit with
`git log -G'^version: ' -- pubspec.yaml`.

## Sending for review

While an app has a policy rejection open, Play will not send an API commit for
review: the script then commits with `changesNotSentForReview=true` and says
so. The release sits under Play Console → Publishing overview → "Changes not
yet submitted for review"; pressing **Submit N changes for review** there sends
it. That button also sends any other pending change listed with it, so check
the list and ask the user before pressing it.
