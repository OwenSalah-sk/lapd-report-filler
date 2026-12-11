"""Check GitHub Releases for a newer Windows build."""

import json
import re
from dataclasses import dataclass
from http.client import HTTPException
from typing import Optional
from urllib.request import Request, urlopen


REPOSITORY = "OwenSalah-sk/lapd-report-filler"
LATEST_RELEASE_URL = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
WINDOWS_ASSET_NAME = "LAPD-Report-Filler-windows-x64.exe"


class UpdateCheckError(Exception):
    """The latest release could not be checked."""


@dataclass(frozen=True)
class AvailableUpdate:
    version: str
    download_url: str


def _version_parts(tag: str):
    match = re.fullmatch(r"v?([0-9]+)\.([0-9]+)\.([0-9]+)", tag)
    return tuple(map(int, match.groups())) if match else None


def check_for_update(current_version: str) -> Optional[AvailableUpdate]:
    request = Request(LATEST_RELEASE_URL, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": f"LAPD-Report-Filler/{current_version}",
    })
    try:
        with urlopen(request, timeout=8) as response:
            release = json.load(response)
        if not isinstance(release, dict):
            raise ValueError("Expected a GitHub release object")
        tag, assets = release.get("tag_name"), release.get("assets")
        if not isinstance(tag, str) or not isinstance(assets, list):
            raise ValueError("Release tag or assets are missing")
        current, latest = _version_parts(current_version), _version_parts(tag)
        if current is None:
            raise ValueError("Invalid application version")
    except (OSError, HTTPException, ValueError) as exc:
        raise UpdateCheckError("Could not check the latest GitHub release") from exc

    if release.get("draft") or release.get("prerelease") or latest is None or latest <= current:
        return None
    if not any(
        isinstance(asset, dict)
        and asset.get("name") == WINDOWS_ASSET_NAME
        and asset.get("state") == "uploaded"
        for asset in assets
    ):
        return None

    url = f"https://github.com/{REPOSITORY}/releases/download/{tag}/{WINDOWS_ASSET_NAME}"
    return AvailableUpdate(tag, url)
