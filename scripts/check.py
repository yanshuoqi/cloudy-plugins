"""Checks the catalog's entries, and writes the index Cloudy reads.

    python scripts/check.py                    # the entries, and each one's latest release
    python scripts/check.py --offline          # the entries alone
    python scripts/check.py --index index.json # and write the index

The release is checked as Cloudy installs it (internal/plugin/install.go in
nya-owo/cloudy): each zip it could pick, or the source of the release when it
has none, must hold plugin.json at its top or in its one folder, with the
entry's id and the script its main names. Set GH_TOKEN to ask GitHub more often.
Standard library only, so it runs anywhere Python 3.9+ does.
"""

import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS = ROOT / "plugins"
FIELDS = {"id", "name", "description", "author", "repo"}
# Cloudy's own rules: music.ValidSource and plugin.load, and validRepo.
ID = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")
REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
PLATFORMS = ("darwin", "linux", "windows")
MAX_ZIP = 64 << 20


def entry_problems(path, entry):
    problems = []
    if not isinstance(entry, dict):
        return ["is not a JSON object"]
    keys = set(entry)
    if FIELDS - keys:
        problems.append("is missing " + ", ".join(sorted(FIELDS - keys)))
    if keys - FIELDS:
        problems.append("has fields the catalog doesn't know: " + ", ".join(sorted(keys - FIELDS)))
    for key in FIELDS & keys:
        if not isinstance(entry[key], str) or not entry[key].strip():
            problems.append(f"{key} should be text, not empty")
    if problems:
        return problems
    pid = entry["id"]
    if not ID.match(pid) or pid.endswith(".") or ".." in pid or pid == "local":
        problems.append(f"id {pid!r} isn't one Cloudy accepts: lowercase letters, digits, '.', '-', '_', starting with a letter or digit")
    if path.stem != pid:
        problems.append(f"should be named {pid}.json, after its id")
    repo = entry["repo"]
    if not REPO.match(repo) or ".." in repo:
        problems.append(f"repo {repo!r} should be owner/name, as on GitHub")
    if len(entry["name"]) > 40:
        problems.append("name is longer than 40 characters")
    if len(entry["description"]) > 120:
        problems.append("description is longer than 120 characters")
    return problems


def get(url, accept="application/vnd.github+json"):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "cloudy-plugins-check"})
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=60) as res:
        data = res.read(MAX_ZIP + 1)
    if len(data) > MAX_ZIP:
        raise ValueError(f"{url} is larger than {MAX_ZIP >> 20} MiB")
    return data


def plugin_json(archive):
    """plugin.json or manifest.json and the names beside it, found as Cloudy's pluginRoot does."""
    names = archive.namelist()
    descriptor = next((d for d in ("plugin.json", "manifest.json") if d in names), None)
    if descriptor is not None:
        root = ""
    else:
        folders = {n.split("/", 1)[0] for n in names if "/" in n and not n.startswith(".")}
        if len(folders) != 1:
            return None, None
        root = folders.pop() + "/"
        descriptor = next((d for d in ("plugin.json", "manifest.json") if root + d in names), None)
        if descriptor is None:
            return None, None
    return json.loads(archive.read(root + descriptor)), {n[len(root):] for n in names if n.startswith(root)}


def release_problems(entry):
    repo = entry["repo"]
    try:
        rel = json.loads(get(f"https://api.github.com/repos/{repo}/releases/latest"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return [f"{repo} has no published release (or isn't public)"]
        raise
    zips = [a for a in rel.get("assets", []) if a["name"].lower().endswith(".zip")]
    general = [a for a in zips if not any(p in a["name"].lower() for p in PLATFORMS)]
    # A general zip serves every platform; without one, each platform's must work.
    picks = [(a["name"], a["browser_download_url"]) for a in (general[:1] or zips)]
    picks = picks or [("the release's source", rel["zipball_url"])]
    problems = []
    for name, url in picks:
        try:
            archive = zipfile.ZipFile(io.BytesIO(get(url, "application/octet-stream")))
            manifest, files = plugin_json(archive)
        except (OSError, ValueError, zipfile.BadZipFile) as e:
            problems.append(f"{name} of {rel['tag_name']}: can't be read ({e})")
            continue
        where = f"{name} of {rel['tag_name']}"
        if manifest is None:
            problems.append(f"{where}: no plugin.json at its top or in its one folder")
            continue
        if manifest.get("id") != entry["id"]:
            problems.append(f"{where}: plugin.json's id is {manifest.get('id')!r}, not {entry['id']!r}")
        main = manifest.get("main") or "index.js"
        if main not in files:
            problems.append(f"{where}: {main}, which plugin.json's main names, isn't in it")
        if not problems:
            print(f"  {where}: {entry['id']} {manifest.get('version', '')}")
    return problems


def main(argv):
    offline = "--offline" in argv
    index = argv[argv.index("--index") + 1] if "--index" in argv else None
    entries, failed, repos = [], False, {}
    for path in sorted(PLUGINS.glob("*")):
        if path.suffix != ".json":
            print(f"plugins/{path.name}: only <id>.json files belong in plugins/")
            failed = True
            continue
        try:
            entry = json.loads(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as e:
            print(f"plugins/{path.name}: isn't valid UTF-8 JSON ({e})")
            failed = True
            continue
        problems = entry_problems(path, entry)
        if not problems and entry["repo"].lower() in repos:
            problems.append(f"{entry['repo']} is in the catalog already, as plugins/{repos[entry['repo'].lower()]}")
        if not problems:
            repos[entry["repo"].lower()] = path.name
            print(f"plugins/{path.name}: {entry['repo']}")
            if not offline:
                problems = release_problems(entry)
        for p in problems:
            print(f"plugins/{path.name}: {p}")
        failed = failed or bool(problems)
        entries.append(entry)
    if failed:
        return 1
    if index:
        out = {"version": 1, "plugins": [{k: e[k] for k in ("id", "name", "description", "author", "repo")} for e in entries]}
        Path(index).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {index}: {len(entries)} plugins")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
