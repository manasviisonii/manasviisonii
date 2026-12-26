#!/usr/bin/env python3
"""Refresh only designated profile README blocks from public GitHub metadata."""
from __future__ import annotations

import html
import json
import os
import re
from pathlib import Path
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen

USER = os.environ.get("PROFILE_USERNAME", "manasviisonii")
README = Path(__file__).resolve().parents[1] / "README.md"
API_ROOT = "https://api.github.com"
LIMIT = 4
SENTINEL_FALLBACK = f"https://github.com/{USER}?tab=repositories&amp;q=Sentinel"

def normalise(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.casefold())

# Curated work is deliberately kept out of the generated list.
EXCLUDED = {normalise(x) for x in (USER, "ResearchLensAI", "Sentinel X", "Arthsaarthi AI", "ForgeAI")}

def api_get(path: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USER}-profile-refresh",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(API_ROOT + path, headers=headers)
    with urlopen(req, timeout=30) as response:
        return json.load(response)

def public_owned(repos: list[dict]) -> list[dict]:
    return [
        r for r in repos
        if r.get("private") is False and not r.get("fork") and not r.get("archived")
        and (r.get("owner") or {}).get("login", "").casefold() == USER.casefold()
        and isinstance(r.get("name"), str)
    ]

def repo_url(name: str) -> str:
    return f"https://github.com/{quote(USER, safe='')}/{quote(name, safe='')}"

def portfolio_url(raw: str | None) -> str:
    """Use only the public profile Website field, never guess a deployed URL."""
    value = (raw or "").strip()
    if not value or any(c.isspace() for c in value):
        return ""
    if "://" not in value:
        value = "https://" + value
    try:
        parts = urlsplit(value)
    except ValueError:
        return ""
    if parts.scheme not in {"https", "http"} or not parts.hostname or "." not in parts.hostname:
        return ""
    if parts.username or parts.password:
        return ""
    host = parts.hostname.casefold()
    if any(host == domain or host.endswith("." + domain) for domain in ("linkedin.com", "github.com", "instagram.com", "twitter.com", "x.com")):
        return ""
    return value

def replace_block(text: str, name: str, content: str) -> str:
    start = f"<!-- PROFILE_{name}:START -->"
    end = f"<!-- PROFILE_{name}:END -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"Expected exactly one {name} generated block.")
    a = text.index(start) + len(start)
    b = text.index(end)
    if a > b:
        raise ValueError(f"Generated block {name} has reversed markers.")
    return text[:a] + "\n" + (content.rstrip() + "\n" if content.strip() else "") + text[b:]

def render_repos(repos: list[dict]) -> str:
    recent = sorted(
        [r for r in repos if normalise(r["name"]) not in EXCLUDED],
        key=lambda r: r.get("pushed_at") or r.get("created_at") or "",
        reverse=True,
    )[:LIMIT]
    if not recent:
        return f'<p><a href="https://github.com/{USER}?tab=repositories">Browse All Public Repositories ↗</a></p>'
    lines = ["<ul>"]
    for r in recent:
        name = html.escape(r["name"])
        url = html.escape(repo_url(r["name"]), quote=True)
        desc = " ".join((r.get("description") or "").split())
        if len(desc) > 125:
            desc = desc[:122].rstrip() + "…"
        extra = f' — {html.escape(desc)}' if desc else ""
        lines.append(f'  <li><a href="{url}"><strong>{name}</strong></a>{extra}</li>')
    lines.append("</ul>")
    lines.append(f'<p><a href="https://github.com/{USER}?tab=repositories">Browse All Public Repositories ↗</a></p>')
    return "\n".join(lines)

def update_readme(text: str, profile: dict, raw_repos: list[dict]) -> str:
    repos = public_owned(raw_repos)
    website = portfolio_url(profile.get("blog"))
    portfolio = f'  &nbsp;·&nbsp; <a href="{html.escape(website, quote=True)}">Portfolio</a>' if website else ""
    result = replace_block(text, "PORTFOLIO", portfolio)
    result = replace_block(result, "REPOS", render_repos(repos))
    # If a public repository is published with the exact Sentinel X name, replace
    # the temporary filtered-list link. Hand-edited URLs are left untouched.
    sentinel = next((r for r in repos if normalise(r["name"]) == "sentinelx"), None)
    if sentinel:
        result = result.replace(SENTINEL_FALLBACK, html.escape(repo_url(sentinel["name"]), quote=True))
    return result

def main():
    # Both responses must succeed before anything is written.
    user = quote(USER, safe="")
    profile = api_get("/users/" + user)
    repos = api_get("/users/" + user + "/repos?type=owner&sort=pushed&direction=desc&per_page=100")
    if not isinstance(profile, dict) or not isinstance(repos, list):
        raise TypeError("Unexpected GitHub response")
    before = README.read_text(encoding="utf-8")
    after = update_readme(before, profile, repos)
    if before != after:
        README.write_text(after, encoding="utf-8")
        print("README generated sections refreshed.")
    else:
        print("No profile changes; no commit needed.")

if __name__ == "__main__":
    main()
