"""Sample public merged PRs. Keep the unredacted cache outside the repository."""

import json
from pathlib import Path
import subprocess
import sys
import time

REPOS = (
    "microsoft/vscode", "microsoft/PowerToys", "microsoft/TypeScript",
    "dotnet/runtime", "dotnet/aspnetcore", "dotnet/roslyn", "dotnet/maui",
    "elastic/kibana", "storybookjs/storybook", "denoland/deno",
)
PERIODS = (("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "11-30"))
AGENT = "copilot-swe-agent"
QUERY = """
query($term: String!, $after: String) {
  search(query: $term, type: ISSUE, first: 100, after: $after) {
    issueCount
    pageInfo { endCursor hasNextPage }
    nodes {
      ... on PullRequest {
        number createdAt mergedAt lastEditedAt body
        repository { nameWithOwner }
        author { __typename login }
        editor { __typename login }
      }
    }
  }
}
"""


def windows():
    for repo in REPOS:
        for i, (start, end) in enumerate(PERIODS, 1):
            for year, agent in ((2021, False), (2026, False), (2026, True)):
                key = f"{repo.replace('/', '-')}-{year}-{i}-{'agent' if agent else 'all'}"
                term = f"repo:{repo} is:pr is:merged created:{year}-{start}..{year}-{end} sort:created-asc"
                if agent:
                    term += f" author:app/{AGENT}"
                yield key, term, 1 if agent else 2


def disclosure_windows():
    for repo in REPOS:
        key = f"{repo.replace('/', '-')}-2026-disclosure"
        term = (f"repo:{repo} is:pr is:merged created:2026-01-01..2026-11-30 "
                '"description was generated" "Copilot" in:body sort:created-asc')
        yield key, term, 10


def fetch(term, after):
    args = ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"term={term}"]
    if after:
        args += ["-f", f"after={after}"]
    for attempt in range(4):
        try:
            result = json.loads(subprocess.check_output(args))
            if result.get("errors"):
                raise ValueError(result["errors"])
            return result["data"]["search"]
        except (subprocess.CalledProcessError, ValueError):
            if attempt == 3:
                raise
            time.sleep(5 * 2**attempt)


def collect(directory, searches):
    directory.mkdir(parents=True, exist_ok=True)
    for key, term, pages in searches:
        path = directory / (key + ".json")
        if path.exists():
            continue
        after, records = None, []
        for _ in range(pages):
            page = fetch(term, after)
            records.extend(page["nodes"])
            if not page["pageInfo"]["hasNextPage"]:
                break
            after = page["pageInfo"]["endCursor"]
        print(key, len(records), page["issueCount"], flush=True)
        path.write_text(json.dumps(dict(query=term, nodes=records)), encoding="utf-8")


if __name__ == "__main__":
    collect(Path(sys.argv[1]), [*windows(), *disclosure_windows()])
