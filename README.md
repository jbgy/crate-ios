# Crate for iOS

[![App](https://github.com/jbgy/crate-ios/actions/workflows/app.yml/badge.svg)](https://github.com/jbgy/crate-ios/actions/workflows/app.yml)
[![Feed](https://github.com/jbgy/crate-ios/actions/workflows/feed.yml/badge.svg)](https://github.com/jbgy/crate-ios/actions/workflows/feed.yml)
[![Release](https://github.com/jbgy/crate-ios/actions/workflows/release.yml/badge.svg)](https://github.com/jbgy/crate-ios/actions/workflows/release.yml)
[![AltStore source](https://img.shields.io/badge/AltStore%20%C2%B7%20SideStore%20%C2%B7%20Feather-add%20source-E8833A)](https://altdirect.app/?url=https%3A%2F%2Fraw.githubusercontent.com%2Fjbgy%2Fcrate-ios%2Frefs%2Fheads%2Fmain%2Fdocs%2Fapps.json)
[![Download](https://img.shields.io/badge/download-IPA-2EA043)](https://github.com/jbgy/crate-ios/releases/latest)
![Platforms](https://img.shields.io/badge/platforms-iOS%20%7C%20iPadOS-E8833A)
![Swift](https://img.shields.io/badge/Swift-SwiftUI-orange)

The native iOS app for [Crate](https://github.com/SmoothCLI/crate), a self-hosted music
downloader and library. Connect to your own Crate server to send links to the download
queue, review what will be fetched, and browse the music library on the go.
No server address or credentials are bundled: the app only talks to the instance you
enter.

<h3 align="center">
  <a href="https://altdirect.app/?url=https%3A%2F%2Fraw.githubusercontent.com%2Fjbgy%2Fcrate-ios%2Frefs%2Fheads%2Fmain%2Fdocs%2Fapps.json"><img src="https://altdirect.app/assets/png/AltSource_Blue.png" width="200" alt="Add the Crate source to AltStore, SideStore or Feather"></a>
  &nbsp;
  <a href="https://github.com/jbgy/crate-ios/releases/latest"><img src="https://altdirect.app/assets/png/Download_Blue.png" width="200" alt="Download the latest unsigned IPA"></a>
</h3>

## Features

- **Connect to your server:** enter the address of a Crate instance and sign in with the
  owner account, a two-factor code, or the app API key. Credentials are kept in the
  iOS Keychain, so the app reopens straight into the library.
- **First-time setup:** if the server has no owner yet, the app can finish the initial
  setup without opening a browser.
- **Queue links:** inspect a link with yt-dlp, review the title, artist, album, format
  and tracks, check for conflicts, then queue the download.
- **Live queue:** watch running jobs and per-track progress, retry or clear finished
  jobs, and see errors as they happen.
- **Library browser:** search by title, artist or album; sort by album order, title,
  artist, album, recently added or size; read track metadata, cover art and file paths.
- **Preview mode:** without signing in, browse read-only sample content so the app can be
  tried before connecting a server.
- **Cover art:** library covers are fetched with the owner's credentials; external
  source thumbnails are fetched without them so the key never leaves the Crate server.
- iPhone and iPad from one SwiftUI codebase, with light, dark and tinted app icons.

## Requirements

- Xcode 27 or newer to build: the project uses Xcode's synchronized folder format.
- The app itself runs on **iOS 17 and later**.
- No Apple Developer account needed to build: the app runs in the simulator and the
  unsigned `.ipa` below is re-signed by whatever sideloader you use.

## Build and run

```bash
open Crate.xcodeproj          # then pick the Crate scheme
```

or from the terminal:

```bash
xcodebuild -project Crate.xcodeproj -scheme Crate -configuration Debug \
  -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build
```

## Install on a device

Every tagged release publishes an unsigned `.ipa`, which is what AltStore, SideStore,
Feather, ESign, Sideloadly and TrollStore expect — they re-sign it with your own
certificate.

**Add the source (recommended, updates automatically):**

```
https://raw.githubusercontent.com/jbgy/crate-ios/refs/heads/main/docs/apps.json
```

One-tap add with [AltDirect](https://altdirect.app/?url=https%3A%2F%2Fraw.githubusercontent.com%2Fjbgy%2Fcrate-ios%2Frefs%2Fheads%2Fmain%2Fdocs%2Fapps.json):
it offers AltStore Classic, SideStore, Feather, StikStore and TrollApps buttons. In ESign,
paste the same URL into *Sources*, or install the `.ipa` from the release page directly.

**Or build it yourself:**

```bash
./scripts/build-ipa.sh                 # build/Crate-<version>-<build>-unsigned.ipa
./scripts/build-ipa.sh --signed TEAM   # signed with your Apple team
./scripts/upload-ipa.sh                # build it and put it on catbox (verified)
```

## Releasing

Pushing a tag runs the whole pipeline:

```bash
git tag v0.1.0 && git push origin v0.1.0
```

`.github/workflows/release.yml` builds the unsigned IPA with `VERSION_OVERRIDE` from the
tag and a `BUILD_NUMBER_OVERRIDE` that `scripts/build-number.py` derives from the same tag
(`v0.1.0` → `100`), so a release keeps its build number when a run is retried. It adds the
version to `docs/apps.json` (download URL, size, SHA-256, minimum OS, plus a news entry
per release), creates the GitHub release with the IPA attached, and commits the refreshed
feed back to `main` — so people who added the source get the update through
AltStore/Feather without doing anything. The same run regenerates the landing page and
the current month's post from that feed.

`app.yml` builds the iOS app on every push and pull request, and `feed.yml` validates the
AltStore feed and checks the generated site matches it.
