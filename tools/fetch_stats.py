"""Fetch GitHub statistics into cache/: stats.json for the card, calendar.json
for the Pac-Man contribution board, and loc.json for per-repo LOC memoisation.

By default this queries public owned repositories only (privacy: PUBLIC) so
private repository names are never written into cache/loc.json in this public
profile repository. Set INCLUDE_PRIVATE=1 together with a PAT in STATS_TOKEN
to include private repositories as well.

Usage:
    GITHUB_TOKEN=... python tools/fetch_stats.py
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "cache"
STATS_OUT = CACHE / "stats.json"
LOC_CACHE = CACHE / "loc.json"
CALENDAR_OUT = CACHE / "calendar.json"

LOGIN = os.environ.get("GH_LOGIN", "yuxuan6426")
INCLUDE_PRIVATE = os.environ.get("INCLUDE_PRIVATE", "0") == "1"
ENDPOINT = "https://api.github.com/graphql"
TOKEN = os.environ.get("GITHUB_TOKEN")

session = requests.Session()


def query(document: str, variables: dict, attempt: int = 0) -> dict:
    """POST a GraphQL document, retrying on secondary rate limits."""
    resp = session.post(
        ENDPOINT,
        json={"query": document, "variables": variables},
        headers={"Authorization": f"bearer {TOKEN}"},
        timeout=30,
    )
    if resp.status_code in (403, 429) and attempt < 3:
        wait = int(resp.headers.get("Retry-After", 60))
        print(f"  rate limited, sleeping {wait}s", file=sys.stderr)
        time.sleep(wait)
        return query(document, variables, attempt + 1)

    resp.raise_for_status()
    payload = resp.json()
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {json.dumps(payload['errors'], indent=2)}")
    return payload["data"]


REPOS_Q_PUBLIC = """
query($login:String!, $after:String) {
  user(login:$login) {
    id
    createdAt
    followers { totalCount }
    allOwned: repositories(ownerAffiliations:OWNER, privacy:PUBLIC, first:1) {
      totalCount
    }
    repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:100, after:$after) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        nameWithOwner
        isPrivate
        stargazerCount
        defaultBranchRef { target { ... on Commit { oid } } }
      }
    }
  }
}
"""

REPOS_Q_ALL = """
query($login:String!, $after:String) {
  user(login:$login) {
    id
    createdAt
    followers { totalCount }
    allOwned: repositories(ownerAffiliations:OWNER, first:1) {
      totalCount
    }
    repositories(ownerAffiliations:OWNER, isFork:false, first:100, after:$after) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        nameWithOwner
        isPrivate
        stargazerCount
        defaultBranchRef { target { ... on Commit { oid } } }
      }
    }
  }
}
"""

CALENDAR_Q = """
query($login:String!) {
  user(login:$login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date weekday contributionCount contributionLevel }
        }
      }
    }
  }
}
"""

LEVELS = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}

CONTRIB_Q = """
query($login:String!) {
  user(login:$login) {
    repositoriesContributedTo(
      first:1,
      contributionTypes:[COMMIT, PULL_REQUEST, REPOSITORY]
    ) { totalCount }
  }
}
"""

COMMITS_Q = """
query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    contributionsCollection(from:$from, to:$to) {
      totalCommitContributions
      restrictedContributionsCount
    }
  }
}
"""

HISTORY_Q = """
query($owner:String!, $name:String!, $authorId:ID!, $after:String) {
  repository(owner:$owner, name:$name) {
    defaultBranchRef {
      target { ... on Commit {
        history(first:100, after:$after, author:{id:$authorId}) {
          totalCount
          pageInfo { hasNextPage endCursor }
          nodes { additions deletions }
        }
      }}
    }
  }
}
"""


def fetch_repos() -> tuple[dict, list[dict]]:
    """Return (user_meta, repos). Paginates through owned, non-fork repos."""
    repos: list[dict] = []
    meta: dict = {}
    after = None
    doc = REPOS_Q_ALL if INCLUDE_PRIVATE else REPOS_Q_PUBLIC
    while True:
        data = query(doc, {"login": LOGIN, "after": after})["user"]
        if not meta:
            meta = {
                "id": data["id"],
                "createdAt": data["createdAt"],
                "followers": data["followers"]["totalCount"],
                "repos": data["allOwned"]["totalCount"],
                "source_repos": data["repositories"]["totalCount"],
            }
        repos.extend(data["repositories"]["nodes"])
        page = data["repositories"]["pageInfo"]
        if not page["hasNextPage"]:
            return meta, repos
        after = page["endCursor"]


def fetch_commit_total(created_at: str) -> int:
    """Sum commit contributions year by year from account creation to now."""
    start = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    total = 0
    cursor = start
    while cursor < now:
        try:
            next_year = cursor.replace(year=cursor.year + 1)
        except ValueError:
            next_year = cursor.replace(year=cursor.year + 1, day=28)
        end = min(next_year, now)
        c = query(COMMITS_Q, {
            "login": LOGIN,
            "from": cursor.isoformat().replace("+00:00", "Z"),
            "to": end.isoformat().replace("+00:00", "Z"),
        })["user"]["contributionsCollection"]
        total += c["totalCommitContributions"] + c["restrictedContributionsCount"]
        cursor = end
    return total


def cache_key_for(repo: dict) -> str:
    """Keep public repo names readable; hash private repo names if ever enabled."""
    name = repo["nameWithOwner"]
    if repo.get("isPrivate"):
        digest = hashlib.sha256(name.encode("utf-8")).hexdigest()[:16]
        return f"private:{digest}"
    return name


def fetch_loc(repos: list[dict], author_id: str) -> tuple[int, int]:
    """Total additions/deletions authored across repos, memoised by head OID."""
    old_cache = json.loads(LOC_CACHE.read_text(encoding="utf-8")) if LOC_CACHE.exists() else {}
    new_cache: dict[str, dict] = {}
    added = deleted = 0
    walked = reused = 0

    for repo in repos:
        name = repo["nameWithOwner"]
        ckey = cache_key_for(repo)
        target = (repo.get("defaultBranchRef") or {}).get("target") or {}
        head = target.get("oid")
        if not head:
            continue

        hit = old_cache.get(ckey)
        if hit and hit.get("oid") == head:
            new_cache[ckey] = hit
            added += hit["added"]
            deleted += hit["deleted"]
            reused += 1
            continue

        owner, short = name.split("/", 1)
        r_add = r_del = 0
        after = None
        while True:
            repo_data = query(HISTORY_Q, {
                "owner": owner,
                "name": short,
                "authorId": author_id,
                "after": after,
            })["repository"]
            if not repo_data or not repo_data.get("defaultBranchRef"):
                break
            hist = repo_data["defaultBranchRef"]["target"]["history"]
            for node in hist["nodes"]:
                r_add += node["additions"]
                r_del += node["deletions"]
            if not hist["pageInfo"]["hasNextPage"]:
                break
            after = hist["pageInfo"]["endCursor"]

        new_cache[ckey] = {"oid": head, "added": r_add, "deleted": r_del}
        added += r_add
        deleted += r_del
        walked += 1
        label = ckey if repo.get("isPrivate") else name
        print(f"  walked {label}: +{r_add:,} -{r_del:,}")

    CACHE.mkdir(exist_ok=True)
    LOC_CACHE.write_text(json.dumps(new_cache, indent=2, sort_keys=True), encoding="utf-8")
    print(f"  loc cache: {walked} walked, {reused} reused")
    return added, deleted


def fetch_calendar() -> dict:
    """Weeks as seven weekday slots (0 = Sunday), None where a day doesn't exist yet."""
    cal = query(CALENDAR_Q, {"login": LOGIN})["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = []
    for week in cal["weeks"]:
        slots: list[dict | None] = [None] * 7
        for day in week["contributionDays"]:
            slots[day["weekday"]] = {
                "date": day["date"],
                "count": day["contributionCount"],
                "level": LEVELS[day["contributionLevel"]],
            }
        weeks.append(slots)
    return {"total": cal["totalContributions"], "weeks": weeks}


def main() -> None:
    if not TOKEN:
        raise SystemExit("GITHUB_TOKEN is not set")

    scope = "public+private" if INCLUDE_PRIVATE else "public"
    print(f"fetching stats for {LOGIN} ({scope})")
    meta, repos = fetch_repos()
    print(f"  repos: {meta['repos']} ({meta['source_repos']} non-fork)")

    stars = sum(r["stargazerCount"] for r in repos)
    contrib = query(CONTRIB_Q, {"login": LOGIN})["user"]["repositoriesContributedTo"]["totalCount"]
    commits = fetch_commit_total(meta["createdAt"])
    added, deleted = fetch_loc(repos, meta["id"])
    calendar = fetch_calendar()

    stats = {
        "scope": scope,
        "repos": meta["repos"],
        "source_repos": meta["source_repos"],
        "contrib": contrib,
        "stars": stars,
        "contributions": calendar["total"],
        "commits": commits,
        "followers": meta["followers"],
        "loc": added - deleted,
        "added": added,
        "deleted": deleted,
        "updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    CACHE.mkdir(exist_ok=True)
    STATS_OUT.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))

    CALENDAR_OUT.write_text(json.dumps(calendar, indent=1), encoding="utf-8")
    print(f"  calendar: {len(calendar['weeks'])} weeks, {calendar['total']} contributions")


if __name__ == "__main__":
    main()
