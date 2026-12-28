#!/usr/bin/env python3
"""Generate apps.json from the latest IPA assets in configured GitHub releases."""

from __future__ import annotations

import json
import os
import re
import urllib.request
import zipfile
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from plistlib import loads as load_plist


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "apps.json"
REPOSITORIES = (
    ("huami1314", "WCLab", "微信实验室"),
    ("huami1314", "GestaltX", "GestaltX"),
)


def request_json(url: str):
    token = os.environ.get("GITHUB_TOKEN")
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "sidestore-source-updater",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(
        url,
        headers=headers,
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def download_bytes(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "sidestore-source-updater"})
    with urllib.request.urlopen(request, timeout=180) as response:
        return response.read()


def ipa_metadata(ipa_url: str) -> tuple[str, str]:
    data = download_bytes(ipa_url)
    with zipfile.ZipFile(BytesIO(data)) as archive:
        info_paths = [
            name for name in archive.namelist()
            if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", name)
        ]
        if not info_paths:
            raise RuntimeError(f"IPA has no Payload/*.app/Info.plist: {ipa_url}")
        info = load_plist(archive.read(info_paths[0]))

    bundle_id = info.get("CFBundleIdentifier")
    version = info.get("CFBundleShortVersionString")
    if not bundle_id or not version:
        raise RuntimeError(f"IPA metadata is missing bundle ID or version: {ipa_url}")
    return str(bundle_id), str(version)


def latest_ipa(owner: str, repo: str) -> dict:
    release = request_json(f"https://api.github.com/repos/{owner}/{repo}/releases/latest")
    assets = release.get("assets", [])
    ipa_assets = [asset for asset in assets if asset.get("name", "").lower().endswith(".ipa")]
    if not ipa_assets:
        raise RuntimeError(f"Latest release for {owner}/{repo} has no .ipa asset")

    # Prefer the standard sideload build if a release includes multiple IPAs.
    ipa_assets.sort(key=lambda asset: ("troll" in asset["name"].lower(), asset["name"].lower()))
    asset = ipa_assets[0]
    url = asset.get("browser_download_url")
    if not url:
        raise RuntimeError(f"IPA asset has no download URL: {asset.get('name')}")

    bundle_id, version = ipa_metadata(url)
    published = release.get("published_at") or datetime.now(timezone.utc).isoformat()
    description = (release.get("body") or "").strip() or repo
    size = int(asset.get("size", 0))
    icon_url = f"https://github.com/{owner}.png?size=512"
    return {
        "name": repo,
        "bundleIdentifier": bundle_id,
        "developerName": owner,
        "subtitle": "",
        "localizedDescription": description,
        "iconURL": icon_url,
        # Keep legacy fields for source readers that predate AltSource v2.
        "version": version,
        "versionDate": published,
        "versionDescription": description,
        "downloadURL": url,
        "size": size,
        "versions": [{
            "version": version,
            "date": published,
            "downloadURL": url,
            "size": size,
            "localizedDescription": description,
        }],
    }


def main() -> None:
    apps = []
    for owner, repo, subtitle in REPOSITORIES:
        app = latest_ipa(owner, repo)
        app["subtitle"] = subtitle
        apps.append(app)
        print(f"Found {app['name']} {app['versions'][0]['version']} ({app['bundleIdentifier']})")

    source = {
        "name": "321-apps",
        "identifier": "io.github.majinnn.321-apps",
        "sourceURL": "https://raw.githubusercontent.com/majinnn/321-apps/main/apps.json",
        "iconURL": "https://github.com/huami1314.png?size=512",
        "apps": apps,
    }
    OUTPUT.write_text(json.dumps(source, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
