# 321-apps

This repository publishes an AltStore-compatible source for SideStore. A GitHub Actions workflow checks the latest GitHub Releases for the configured projects every six hours, reads each IPA's actual bundle ID and marketing version, and updates `apps.json` when releases change. Apps are sorted by release date, newest first. A project is listed only when its latest published release has a downloadable `.ipa`; projects without a published IPA are reported as skipped in the Action log.

## Add to SideStore

After pushing this repository to GitHub, add this URL in SideStore → Sources → `+`:

```text
https://cdn.jsdelivr.net/gh/majinnn/321-apps@main/apps.json
```

You can also use the one-tap URL:

```text
sidestore://source?url=https://cdn.jsdelivr.net/gh/majinnn/321-apps@main/apps.json
```

The source is served through jsDelivr at `https://cdn.jsdelivr.net/gh/majinnn/321-apps@main/apps.json` so clients do not need to fetch the JSON directly from GitHub.

## First run

1. Push this repository to GitHub.
2. In the repository, open **Settings → Actions → General → Workflow permissions** and allow read and write access to the repository contents. The workflow also declares `contents: write`.
3. Open **Actions → Update 321-apps source → Run workflow** to generate the first populated source immediately. It then runs every six hours.
4. If the run fails because a release has no IPA, check that the upstream project's latest non-draft, non-prerelease Release contains a `.ipa` asset. TrollStore `.tipa` files are intentionally ignored.

The workflow reads the release asset itself to get the IPA's `CFBundleIdentifier` and `CFBundleShortVersionString`, so those fields do not need to be guessed. It downloads each IPA during the workflow run but does not copy IPA files into this repository; the source points to the upstream GitHub Release asset.

Each app entry includes the required `iconURL` and `localizedDescription` fields, along with legacy top-level version fields for broader source-reader compatibility. To assign individual icons, add entries to `ICON_URLS` in `scripts/update_source.py`, using `(GitHub owner, repository)` as the key and a public direct image URL as the value. For example:

```python
ICON_URLS = {
    ("huami1314", "WCLab"): "https://cdn.jsdelivr.net/gh/majinnn/321-apps@main/icons/wclab.png",
    ("LinkPass888", "AirBeep"): "https://cdn.jsdelivr.net/gh/majinnn/321-apps@main/icons/airbeep.png",
}
```

If a project is not in `ICON_URLS`, its entry uses the developer's GitHub avatar. To host custom icons in this repository, add the image files under `icons/` and use their jsDelivr URLs as shown above. After editing the map and adding the files, run the GitHub Actions workflow to regenerate `apps.json`. IPA download links still point to upstream GitHub Releases.

The update script is in [`scripts/update_source.py`](scripts/update_source.py). Its `REPOSITORIES` list tracks WCLab, GestaltX, WQFiles, mloc, GlassForSlabs, Placard, BattLab, LiveContainer-Ultimate, AirBeep, RedditFilter, WorkTweaks, Camlo, kumone, iReloc, SideInstaller, Reloc, 3uFPSync-iOS, ipadn, Awe, lara-f2, FilzaJailed27, and GlassKing. Entries without a published IPA release are skipped so they cannot block the other apps.
