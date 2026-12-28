"""Pin the newest complete ec-jt Qwen DMG after checking both release assets."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

REPO = "ec-jt/deepseek-harness"
CASK = Path(__file__).resolve().parents[1] / "Casks" / "deepseek-harness-qwen.rb"
VERSION = re.compile(r"([0-9]+)\.([0-9]+)\.([0-9]+)(?:-rc\.([0-9]+))?-qwen\.([0-9]+)")
SHA = re.compile("[0-9a-f]{64}")


def version_key(version):
    match = VERSION.fullmatch(version)
    if not match:
        raise ValueError("Unexpected Qwen version")
    major, minor, patch, rc, revision = match.groups()
    return (int(major), int(minor), int(patch), rc is None, int(rc or 0), int(revision))


def latest(releases):
    candidates = []
    for release in releases:
        tag = release["tag_name"]
        if release["draft"] or not tag.startswith("v") or not VERSION.fullmatch(tag[1:]):
            continue
        version = tag[1:]
        name = f"DeepSeek-Harness-Qwen-{version}-mac-arm64-adhoc.dmg"
        assets = {a["name"]: a for a in release["assets"] if a["state"] == "uploaded"}
        if name in assets and name + ".sha256" in assets:
            candidates.append((version, name, assets))
    return max(candidates, key=lambda item: version_key(item[0]))


def checksum(version, name):
    url = f"https://github.com/{REPO}/releases/download/v{version}/{name}.sha256"
    return subprocess.check_output([
        "curl", "--proto", "=https", "--proto-redir", "=https", "--fail", "--silent",
        "--show-error", "--location", "--retry", "2", "--max-time", "30", "--max-filesize", "1024", url,
    ])


def update(text, releases, download=checksum):
    version, name, assets = latest(releases)
    old = re.findall(r'^  version "([^"]+)"$', text, re.M)
    pins = re.findall(r'^  sha256 "([a-f0-9]{64})"$', text, re.M)
    if len(old) != 1 or len(pins) != 1:
        raise ValueError("Expected one cask version and one checksum")
    if version_key(version) < version_key(old[0]):
        raise ValueError("Refusing to downgrade the cask")
    manifest = download(version, name)
    if hashlib.sha256(manifest).hexdigest() != assets[name + ".sha256"]["digest"].removeprefix("sha256:"):
        raise ValueError("Checksum file does not match the GitHub digest")
    digest, filename = manifest.decode("ascii").split()
    if not SHA.fullmatch(digest) or filename != name or "sha256:" + digest != assets[name]["digest"]:
        raise ValueError("DMG checksum or filename mismatch")
    if version_key(version) == version_key(old[0]):
        if digest != pins[0] or version != old[0]:
            raise ValueError("Refusing to replace an existing version")
        return text
    return text.replace(f'  version "{old[0]}"', f'  version "{version}"').replace(
        f'  sha256 "{pins[0]}"', f'  sha256 "{digest}"'
    )


if __name__ == "__main__":
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100",
    ]))
    current = CASK.read_text()
    result = update(current, [item for page in pages for item in page])
    if result != current:
        CASK.write_text(result)
        print("Updated Qwen cask")
    else:
        print("Cask already matches the verified release")
