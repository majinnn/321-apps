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
from urllib.error import HTTPError


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "apps.json"
REPOSITORIES = (
    ("huami1314", "WCLab", "微信实验室"),
    ("huami1314", "GestaltX", "GestaltX"),
    ("kolbicz", "WQFiles", "文件管理与缓存清理"),
    ("huami1314", "mloc", "虚拟定位工具"),
    ("VincentGan260", "GlassForSlabs", "直板也要玻璃"),
    ("LinkPass888", "placard", "Placard"),
    ("huami1314", "BattLab", "电池遥测查看器"),
    ("123huaiyy", "LiveContainer-Ultimate", "LiveContainer 三合一版"),
    ("LinkPass888", "AirBeep", "系统提示音控制"),
    ("and101", "RedditFilter", "Reddit 内容过滤"),
    ("adnan120hz", "WorkTweaks", "iOS 系统功能调整"),
    ("Kianuni", "Camlo", "动态锁屏壁纸"),
    ("missuo", "kumone", "雲の音音乐播放器"),
    ("copymuse", "iReloc", "iReloc 虚拟定位"),
    ("FrizzleM", "SideInstaller", "SideStore 安装工具"),
    ("Reukix", "Reloc", "Reloc 虚拟外设定位"),
    ("soci-art", "3uFPSync-iOS", "3u 授权同步工具"),
    ("mengangs", "ipadn", "iPad 应用安装工具"),
    ("huami1314", "Awe", "Awe"),
    ("Ping-2o", "lara-f2", "Lara F2"),
    ("34306", "FilzaJailed27", "Filza 文件管理器"),
    ("talltze", "GlassKing", "GlassKing"),
    ("TrollStoreX", "CarEdit", "CarEdit"),
    ("huami1314", "Facet", "Facet"),
    ("kolbicz", "Cyanide-terminus", "Cyanide 终端"),
    ("margbug01", "MyDouyin", "MyDouyin"),
    ("openAnimeFlow", "AnimeFlow", "AnimeFlow"),
    ("Predidit", "Kazumi", "Kazumi"),
    ("fafa888uk", "LilaShift-3.0", "LilaShift 3.0"),
    ("ResistanceTo", "MiniWatts", "MiniWatts"),
)

# Optional app-specific icon URLs. Leave an app out to use its GitHub owner's avatar.
# Use a public direct image URL (for example, a PNG hosted in this repository).
ICON_URLS = {
    ("huami1314", "WCLab"): "https://pic2.ziyuan.wang/user/sakura/2026/12/wclab_9f3d66e53c88e.webp",
    ("huami1314", "GestaltX"): "https://pic2.ziyuan.wang/user/sakura/2026/12/GestaltX_595a1f44e6d90.webp",
    ("kolbicz", "WQFiles"): "https://pic2.ziyuan.wang/user/sakura/2026/12/AppIcon76x76@2x~ipad_e5eca0fd0037d.png",
    ("huami1314", "mloc"): "https://pic2.ziyuan.wang/user/sakura/2026/12/wloc-icon_517b8ea7cdd28.webp",
    ("VincentGan260", "GlassForSlabs"): "https://pic2.ziyuan.wang/user/sakura/2026/12/GlassForSlabs_39f75c84d6dd4.png",
    ("LinkPass888", "placard"): "https://pic2.ziyuan.wang/user/sakura/2026/12/app-icon_55c7e6ca5a8c4.webp",
    ("huami1314", "BattLab"): "https://pic2.ziyuan.wang/user/sakura/2026/12/107_cbaa925684386.png",
    ("123huaiyy", "LiveContainer-Ultimate"): "https://pic2.ziyuan.wang/user/sakura/2026/12/livecontainer_icon_52a6cb6e6a411.webp",
    ("LinkPass888", "AirBeep"): "https://pic2.ziyuan.wang/user/sakura/2026/12/AppIcon76x76@2x~ipad (3)_10d8718d79c70.png",
    ("and101", "RedditFilter"): "https://pic2.ziyuan.wang/user/sakura/2026/12/reddit-appicon_bb895cce3d126.webp",
    ("adnan120hz", "WorkTweaks"): "https://pic2.ziyuan.wang/user/sakura/2026/12/icon-rounded_c46c9f5484126.webp",
    ("Kianuni", "Camlo"): "https://pic2.ziyuan.wang/user/sakura/2026/12/PreviewIcon_c96aca42ab3b6.webp",
    ("missuo", "kumone"): "https://pic2.ziyuan.wang/user/sakura/2026/12/yunicon_a42b31920ffd3.png",
    ("copymuse", "iReloc"): "https://pic2.ziyuan.wang/user/sakura/2026/12/icon_fb1960f679e91.png",
    ("FrizzleM", "SideInstaller"): "https://pic2.ziyuan.wang/user/sakura/2026/12/favicon-192_2506f62759ffa.webp",
    ("Reukix", "Reloc"): "https://pic2.ziyuan.wang/user/sakura/2026/12/icon_21f31305b1c2b.png",
    ("soci-art", "3uFPSync-iOS"): "https://pic2.ziyuan.wang/user/sakura/2026/12/icon_fb250cdb395e3.webp",
    ("mengangs", "ipadn"): "https://pic2.ziyuan.wang/user/sakura/2026/12/ipadn_936787d42e33e.webp",
    ("huami1314", "Awe"): "https://pic2.ziyuan.wang/user/sakura/2026/12/aweicon_feec18ec44534.webp",
    ("Ping-2o", "lara-f2"): "https://pic2.ziyuan.wang/user/sakura/2026/12/lara_cdfe1eb55ef41.webp",
    ("34306", "FilzaJailed27"): "https://pic2.ziyuan.wang/user/sakura/2026/12/doc_iconfz_320_c258d62223f55.webp",
    ("talltze", "GlassKing"): "https://pic2.ziyuan.wang/user/sakura/2026/12/GlassKing_360f9e5c008de.webp",
    ("TrollStoreX", "CarEdit"): "https://pic2.ziyuan.wang/user/sakura/2026/12/CarEdit_5258ea491f206.webp",
    ("huami1314", "Facet"): "https://pic2.ziyuan.wang/user/sakura/2026/12/AppIcon_aed7bf35be389.png",
    ("kolbicz", "Cyanide-terminus"): "https://pic2.ziyuan.wang/user/sakura/2026/12/Cyanide2.0_6d3ed0bd60d82.webp",
    ("margbug01", "MyDouyin"): "https://pic2.ziyuan.wang/user/sakura/2026/12/mydouyin_653f7afe9ee94.webp",
    ("openAnimeFlow", "AnimeFlow"): "https://pic2.ziyuan.wang/user/sakura/2026/12/AnimeFlow_7b1f7b940fe13.webp",
    ("Predidit", "Kazumi"): "https://pic2.ziyuan.wang/user/sakura/2026/12/Kazumi_ios_ba3b91691dca1.webp",
    ("fafa888uk", "LilaShift-3.0"): "https://pic2.ziyuan.wang/user/sakura/2026/12/LilaShift_c24d1c24e0223.webp",
    ("ResistanceTo", "MiniWatts"): "https://pic2.ziyuan.wang/user/sakura/2026/12/MiniWatts_aba8dd6ffb6f9.webp",
}

# Repositories that publish the sideload IPA under a specific release tag.
RELEASE_TAGS = {
    ("margbug01", "MyDouyin"): "mobile-latest",
}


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


def latest_ipa(owner: str, repo: str) -> dict | None:
    release_tag = RELEASE_TAGS.get((owner, repo))
    release_endpoint = (
        f"https://api.github.com/repos/{owner}/{repo}/releases/tags/{release_tag}"
        if release_tag
        else f"https://api.github.com/repos/{owner}/{repo}/releases/latest"
    )
    try:
        release = request_json(release_endpoint)
    except HTTPError as error:
        if error.code == 404:
            print(f"SKIP {owner}/{repo}: no published GitHub release")
            return None
        raise
    assets = release.get("assets", [])
    ipa_assets = [asset for asset in assets if asset.get("name", "").lower().endswith(".ipa")]
    if not ipa_assets:
        print(f"SKIP {owner}/{repo}: latest release has no .ipa asset")
        return None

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
    icon_url = ICON_URLS.get((owner, repo)) or f"https://github.com/{owner}.png?size=512"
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
        if app is None:
            continue
        app["subtitle"] = subtitle
        apps.append(app)
        print(f"Found {app['name']} {app['versions'][0]['version']} ({app['bundleIdentifier']})")
    if not apps:
        raise RuntimeError("No apps with downloadable IPA assets were found; refusing to publish an empty source")

    # Keep the most recently released apps at the top of the source.
    apps.sort(key=lambda app: app["versionDate"], reverse=True)

    source = {
        "name": "321-apps",
        "identifier": "io.github.majinnn.321-apps",
        "sourceURL": "https://cdn.jsdelivr.net/gh/majinnn/321-apps@main/apps.json",
        "apps": apps,
    }
    OUTPUT.write_text(json.dumps(source, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
