# 321-apps

This repository publishes an AltStore-compatible source for SideStore. A GitHub Actions workflow checks the latest GitHub Releases for WCLab and GestaltX every six hours, reads each IPA's actual bundle ID and marketing version, and updates `apps.json` when either release changes.

## Add to SideStore

After pushing this repository to GitHub, add this URL in SideStore → Sources → `+`:

```text
https://raw.githubusercontent.com/majinnn/321-apps/main/apps.json
```

You can also use the one-tap URL:

```text
sidestore://source?url=https://raw.githubusercontent.com/majinnn/321-apps/main/apps.json
```

The repository's Raw URL is `https://raw.githubusercontent.com/majinnn/321-apps/main/apps.json`.

## First run

1. Push this repository to GitHub.
2. In the repository, open **Settings → Actions → General → Workflow permissions** and allow read and write access to the repository contents. The workflow also declares `contents: write`.
3. Open **Actions → Update SideStore source → Run workflow** to generate the first populated source immediately. It then runs every six hours.
4. If the run fails because a release has no IPA, check that the upstream project's latest non-draft, non-prerelease Release contains a `.ipa` asset. TrollStore `.tipa` files are intentionally ignored.

The workflow reads the release asset itself to get the IPA's `CFBundleIdentifier` and `CFBundleShortVersionString`, so those fields do not need to be guessed. It downloads each IPA during the workflow run but does not copy IPA files into this repository; the source points to the upstream GitHub Release asset.

Each app entry includes the required `iconURL` and `localizedDescription` fields, along with legacy top-level version fields for broader source-reader compatibility. The current icon URL uses the developer's GitHub avatar; replace it with an app-specific direct image URL if you want individual app icons.

The update script is in [`scripts/update_source.py`](scripts/update_source.py). Add more `(owner, repository, subtitle)` entries to `REPOSITORIES` to track more apps.
