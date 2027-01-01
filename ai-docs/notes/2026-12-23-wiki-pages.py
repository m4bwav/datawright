"""Writes the wiki pages that repeat what the tool says or prints: Worked-Examples.md and Commands-by-Task.md.

    python 2026-12-23-wiki-pages.py <folder of a clone> <wiki folder>

Worked-Examples: this script runs every command on the page, on made-up files, and pastes the output. The sentences beside the outputs
name figures from them, so run it again for a new version and read the difference before the push.
Commands-by-Task: the tables of SKILL.md, each row with a link to the command's notes at the tag of the plugin's version.
Standard library only; the files are made in a temporary folder.
"""
import csv
import json
import random
import re
import shlex
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

ROOT, WIKI = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
DW = ROOT / "skills" / "datawright" / "scripts" / "dw.py"
VERSION = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
TMP = Path(tempfile.mkdtemp(prefix="dw-wiki-"))
rnd = random.Random(12)


def table(name, head, rows):
    with open(TMP / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(rows)


def make():
    """An invented shop: items, orders, a mailing, and records that arrive late."""
    items = [[f"A{i:03}", rnd.choice(["lamp", "chair", "desk"]), rnd.randrange(20, 400), rnd.choice(["Oslo", "Bergen"])] for i in range(1, 41)]
    table("items-06.csv", ["id", "kind", "price", "store"], items)
    new = [list(r) for r in items if r[0] != "A017"] + [["A041", "stool", 45, "Oslo"]]
    new[3][2] += 30
    new[8][3] = "Bergen" if new[8][3] == "Oslo" else "Oslo"
    table("items-13.csv", ["id", "kind", "price", "store"], new)
    bad = [list(r) for r in new]
    bad[5][2], bad[6][1], bad[7][3] = -20, "lampp", "-"
    table("items-20.csv", ["id", "kind", "price", "store"], bad)
    table("orders.csv", ["order", "customer", "city"], [[1, "c1", "Oslo"], [2, "c2", "Bergen"], [2, "c2", "Bergen"], [3, "c3", "Oslo"], [3, "c3", ""], [4, "c1", "Bergen"]])
    table("mailing.csv", ["customer", "score", "bought"], [[f"c{i}", round(s, 3), int(rnd.random() < s * 0.8)] for i, s in enumerate(rnd.betavariate(2, 5) for _ in range(1200))])
    table("test.csv", ["user", "page", "minutes"], [[f"u{i}", "new" if i % 2 else "old", round(rnd.lognormvariate(1.5 + (0.12 if i % 2 else 0), 0.6), 1)] for i in range(800)])
    rows, start = [], date(2025, 1, 1)
    for d in range(365):
        for _ in range(rnd.choice([1, 2, 2, 3])):
            day = start + timedelta(days=d)
            seen = day + timedelta(days=int(rnd.expovariate(1 / 12)))
            if seen <= date(2025, 12, 31):
                rows.append([day.isoformat(), seen.isoformat()])
    table("deeds.csv", ["signed", "recorded"], rows)
    table("costs.csv", ["name", "dist", "lo", "hi"], [["visits", "lognormal", 800, 2500], ["rate", "beta", 0.01, 0.05]])
    sales = [[f"2025-{1 + i // 40:02}-{1 + i % 28:02}", rnd.choice(["Oslo", "Bergen", "Molde"]), rnd.randrange(1, 9), rnd.randrange(20, 400)] for i in range(240)]
    table("sales.csv", ["date", "shop", "qty", "price", "total"], [[*r, r[2] * r[3] + (900 if i == 130 else 0)] for i, r in enumerate(sales)])
    month = {}
    for d, _, q, p in sales:
        n, t = month.get(d[:7], (0, 0))
        month[d[:7]] = (n + 1, t + q * p)
    month["2025-03"] = (month["2025-03"][0] - 1, month["2025-03"][1] - 512)
    table("monthly.csv", ["month", "orders", "revenue"], [[m, *v] for m, v in month.items()])
    table("by-shop-old.csv", ["shop", "mean_price"], [["Oslo", 211.5], ["Bergen", 198.25], ["Molde", 204.0], ["", 187.0]])
    table("by-shop-new.csv", ["shop", "mean_price"], [["Oslo", 211.5], ["Bergen", 191.75], ["Molde", 204.0]])
    flat = []
    for _ in range(400):
        m, kind = rnd.randrange(1, 13), rnd.choice(["studio", "two rooms", "house"])
        flat.append([m, kind, rnd.randrange(1, 60), round({"studio": 90, "two rooms": 140, "house": 230}[kind] + 6 * abs(m - 6.5) ** 1.5 + rnd.gauss(0, 18))])
    table("rents.csv", ["month", "kind", "door", "price"], flat)


def run(line):
    p = subprocess.run([sys.executable, "-X", "utf8", str(DW), *shlex.split(line)], cwd=TMP, capture_output=True, text=True, encoding="utf-8")
    return ((p.stdout + p.stderr).replace(str(TMP), ".").rstrip(), p.returncode)


def show(line, note="", most=14):
    text, code = run(line)
    lines = text.splitlines()
    cut = [] if len(lines) <= most else [f"... {len(lines) - most} more lines"]
    return f"```sh\npython dw.py {line}\n```\n\n```text\n" + "\n".join(lines[:most] + cut) + f"\n```\n\nExit code {code}." + (f" {note}" if note else "") + "\n"


make()
page = [f"Fifteen commands on made-up files, each with the output `dw.py` {VERSION} printed. `dw.py` stands for the script in the plugin, `skills/datawright/scripts/dw.py`. "
        "The other commands are in [Commands by task](Commands-by-Task).\n",
        "## What changed since last week\n", show("diff items-06.csv items-13.csv --key id", "Work only on the rows it calls new or changed."),
        "The same file twice must give no change. That is the proof that the key and the columns are right:\n", show("diff items-13.csv items-13.csv --key id"),
        "## Can I trust this file\n", show("profile items-20.csv", "Every `warn` line is a prompt to look, not a failure."),
        "## Hold the next pull to saved rules\n", "Write the rules once from a file you trust, and edit them by hand:\n", show("profile items-13.csv --schema-out rules.json", most=3),
        show("check items-20.csv --schema rules.json --key id", "`profile` warned about the store. The price of -20 and the misspelled kind it only describes, so they pass unnoticed there."),
        "## Load by key, twice\n", show("upsert items-13.csv shop.db --table items --key id"), "Run it again and nothing moves:\n", show("upsert items-13.csv shop.db --table items --key id"),
        "## One row per key\n", show("dedupe orders.csv --key order --keep merge --out orders-clean.csv", "Order 2 was there twice. The two rows of order 3 differ, so it is named; `merge` filled the empty city."),
        "## Does the summary add up to its source\n", "`monthly.csv` was built from `sales.csv` by another program. `tally` adds up both by month:\n",
        show("tally sales.csv monthly.csv --by date=month --per month --sum total=revenue --count orders", "March lost an order on the way. In April both hold the same orders but not the same sum: one of them is wrong, and the next section finds the row. `--count` names the column that holds the counts; without it only sums are compared."),
        "## Which row contradicts itself\n", "Every column of this file passes on its own. `rules` finds what nearly all rows keep between their columns, and the row that does not:\n",
        show("rules sales.csv", "8 times 225 is 1,800. `--schema rules.json` writes the rule to a schema, and `check` then holds the next pull to it."),
        "## Did the rewritten query give the same rows\n", "The result of the old query and of the faster one, each written to a file:\n",
        show("same by-shop-old.csv by-shop-new.csv --key shop", "The row without a shop is gone, which an inner join does, and one mean moved. `diff` is for two pulls of a source, `same` for two ways to compute one thing."),
        "## What does the price depend on\n", "`corr FILE` alone sees straight and steadily rising pairs. With `--to` it also sees a curve that turns and a column of words:\n",
        show("corr rents.csv --to price", "Price over the months is a U, so a line explains nothing of it, and `corr rents.csv` without `--to` shows neither column. The share is what a column says alone; it names no cause."),
        "## Is December low, or not all in yet\n", show("late deeds.csv --event signed --arrived recorded", "As the file stands, December is 41% below November. Read at the same age it is 5% below, and about 61 rows are to be expected.", most=16),
        "## Whom to mail\n", "A mailing costs 2, a sale brings 9 before that cost, and 300 people can be reached:\n", show("lift mailing.csv --score score --label bought --benefit 7,-2,0,0 --budget 300"),
        "## Did the new page help\n", show("compare test.csv --group page --value minutes --key user", "The groups go by name, and the difference is the second less the first: people stay 0.8 minutes less on the old page."),
        "## A number from ranges\n", "A campaign costs 2,000. What does one sale cost? `costs.csv` holds one line per input with its 90% range:\n",
        "```text\n" + (TMP / "costs.csv").read_text(encoding="utf-8").replace("\r\n", "\n").rstrip() + "\n```\n",
        show("sim costs.csv --expr \"2000/(visits*rate)\" --over 60", "Put the average inputs into the formula and a sale looks cheaper than it is on average: the flaw of averages."),
        "## A rate seen a few times\n", show("rate --hits 0 --misses 20", "No hit in twenty tries does not mean zero.")]
(WIKI / "Worked-Examples.md").write_bytes("\n".join(page).encode("utf-8"))
print("Worked-Examples.md", len(page), "parts")


def by_task():
    skill = (ROOT / "skills" / "datawright" / "SKILL.md").read_text(encoding="utf-8")
    notes = f"https://github.com/m4bwav/datawright/blob/v{VERSION}/skills/datawright/references/"
    out = [f"Which command does what, for `dw.py` {VERSION}. The last column leads to the command's notes: how to read its output, what it cannot see "
           "and what it was measured on. `dw.py about NAME` prints the same notes, `dw.py NAME --help` the options.\n"]
    n = 0
    for block in re.split(r"(?m)^## ", skill)[1:]:
        m = re.match(r"(.+?) \(\[references/([a-z-]+)\.md\]", block)
        if not m:
            continue
        out.append(f"## {m[1]}\n\n| To | Command | Notes |\n|---|---|---|")
        for to, cmd in re.findall(r"(?m)^\| ([^|`]+) \| `([^|]+?)`[^|]*\|$", block):
            name = cmd.split()[0]
            n += 1
            out[-1] += f"\n| {to} | `dw.py {cmd}` | [{name}]({notes}{m[2]}.md#{name}) |"
        out[-1] += "\n"
    out.append(f"Before you fit a model, read [Before fitting]({notes}models.md#before-fitting) and [Score a model]({notes}models.md#score-a-model).\n")
    (WIKI / "Commands-by-Task.md").write_bytes("\n".join(out).encode("utf-8"))
    print("Commands-by-Task.md", n, "rows")


by_task()
