#!/usr/bin/env python3
"""Check that every README table matches its JSON file, name by name and in order.

Applied AI has one table per sector. Each one is compared with the companies
whose `sector` matches its heading.

Exits 1 and prints the first mismatch per section. The European alternatives
section lives only in the README and is skipped.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    with open(ROOT / "data" / f"{name}.json") as f:
        return json.load(f)


def section(md, header, level):
    m = re.search(
        rf"^{level} {re.escape(header)}\s*$(.*?)^(?:#{{2,{len(level)}}} |---)",
        md,
        re.S | re.M,
    )
    return m.group(1) if m else ""


def rows(text):
    return [m.group(1) for m in re.finditer(r"^\|\s*\[([^\]]+)\]", text, re.M)]


def main():
    md = (ROOT / "README.md").read_text()
    companies = load("companies")
    resources = load("resources")

    applied_ai = companies["applied_ai"]
    applied_md = section(md, "Applied AI", "###")
    sectors = re.findall(r"^#### (.+?)\s*$", applied_md, re.M)

    checks = [
        ("Foundation models", "###", companies["foundation_models"]),
        *(
            (s, "####", [e for e in applied_ai if e.get("sector") == s])
            for s in sectors
        ),
        ("AI infrastructure", "###", companies["infrastructure"]),
        ("AI tools", "###", companies["tools"]),
        ("Research labs", "##", load("research-labs")),
        ("Open source projects", "##", load("open-source")),
        ("Funding and grants", "##", resources["funding"]),
        ("Events and conferences", "##", resources["events"]),
        ("Job boards", "##", resources["job_boards"]),
        ("Communities", "##", resources["communities"]),
        ("Learning resources", "##", resources["learning"]),
    ]

    failed = False
    for header, level, data in checks:
        in_md = rows(section(md, header, level))
        in_json = [e["name"] for e in data]
        if in_md == in_json:
            print(f"ok   {header}: {len(in_md)} entries")
            continue
        failed = True
        only_md = [n for n in in_md if n not in in_json]
        only_json = [n for n in in_json if n not in in_md]
        print(f"FAIL {header}")
        if only_md:
            print(f"       in README, missing from JSON: {', '.join(only_md)}")
        if only_json:
            print(f"       in JSON, missing from README: {', '.join(only_json)}")
        if not only_md and not only_json:
            print("       same entries, different order")

    no_sector = [e["name"] for e in applied_ai if e.get("sector") not in sectors]
    no_heading = rows(applied_md.split("#### ")[0])
    if no_sector or no_heading:
        failed = True
        print("FAIL Applied AI")
        if no_sector:
            print(f"       in JSON, sector missing or unknown: {', '.join(no_sector)}")
        if no_heading:
            print(f"       in README, above the first sector: {', '.join(no_heading)}")

    if failed:
        print("\nREADME and data/ are out of sync.")
        return 1
    print("\nREADME and data/ agree.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
