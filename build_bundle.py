"""Merge solved shards, validate formatting/completeness, and generate WatchApp + FreeWatch outputs."""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SHARDS_DIR = os.environ.get("SHARDS_DIR", os.path.join(ROOT, "shards"))
SHARD_FILES = [
    "tz_1_19.json",
    "tz_20_38.json",
    "pz_1_32.json",
    "pz_33_58.json",
    "pz_59_79.json",
    "pz_80_100.json",
]

REQUIRED_KEYS = ["id", "type", "num", "category", "title", "question", "keywords", "solution", "answer", "note"]
BAD_PATTERNS = [
    (r"\[IMG:", "leftover [IMG:] tag"),
    (r"root\[", "raw OMML root[...]"),
    (r"\^\(", "raw OMML ^(...)"),
    (r"_\(", "raw OMML _(...)"),
    (r"\$", "raw LaTeX $ sign"),
    (r"2 источника|3 источника", "scraped docx artifact"),
]


def main() -> int:
    all_items = []
    for fn in SHARD_FILES:
        fp = os.path.join(SHARDS_DIR, fn)
        if not os.path.exists(fp):
            print(f"MISSING SHARD: {fp}")
            return 1
        data = json.load(open(fp, encoding="utf-8"))
        print(f"Loaded {fn}: {len(data)} items")
        all_items.extend(data)

    # Sort: ТЗ 1..38, then ПЗ 1..100
    all_items.sort(key=lambda x: (0 if x["type"] == "ТЗ" else 1, int(x["num"])))

    # Validate completeness
    expected_tz = {f"ТЗ{i}" for i in range(1, 39)}
    expected_pz = {f"ПЗ{i}" for i in range(1, 101)}
    got_ids = [x["id"] for x in all_items]
    if len(got_ids) != len(set(got_ids)):
        dups = [i for i in got_ids if got_ids.count(i) > 1]
        print("DUPLICATE IDS:", sorted(set(dups)))
        return 1
    got_set = set(got_ids)
    missing = sorted((expected_tz | expected_pz) - got_set)
    extra = sorted(got_set - (expected_tz | expected_pz))
    if missing or extra:
        print("MISSING:", missing, "EXTRA:", extra)
        return 1

    issues = 0
    for item in all_items:
        for k in REQUIRED_KEYS:
            if k not in item:
                print(f"{item['id']}: missing key '{k}'")
                issues += 1
        for k in ("title", "question", "solution", "answer"):
            if not str(item.get(k, "")).strip():
                print(f"{item['id']}: empty field '{k}'")
                issues += 1
        blob = f"{item['title']}\n{item['question']}\n{item['solution']}\n{item['answer']}"
        for pat, desc in BAD_PATTERNS:
            if re.search(pat, blob):
                print(f"WARN {item['id']}: {desc}")
                issues += 1

    print(f"Validation complete: {len(all_items)} items (38 ТЗ + 100 ПЗ), issues={issues}")

    # Attach optional diagram key from data/diagrams_manifest.json
    manifest_path = os.path.join(ROOT, "data", "diagrams_manifest.json")
    diag_keys = set(json.load(open(manifest_path, encoding="utf-8"))) if os.path.exists(manifest_path) else set()
    for item in all_items:
        cand = ("tz" if item["type"] == "ТЗ" else "pz") + str(item["num"])
        item["diagram"] = cand if cand in diag_keys else ""

    # 1. Master data/tickets.json & WatchApp bundle copy
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "WatchApp", "WatchTicketsWatch"), exist_ok=True)
    for out_path in (
        os.path.join(ROOT, "data", "tickets.json"),
        os.path.join(ROOT, "WatchApp", "WatchTicketsWatch", "tickets.json"),
    ):
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(all_items, f, ensure_ascii=False, indent=2)
    print(f"Wrote data/tickets.json & WatchApp/WatchTicketsWatch/tickets.json ({sum(1 for x in all_items if x['diagram'])} diagrams attached)")

    # 2. Standalone FreeWatch/index.html
    tpl_path = os.path.join(ROOT, "FreeWatch", "index_template.html")
    html = open(tpl_path, encoding="utf-8").read()
    # Escape </script> safety
    json_payload = json.dumps(all_items, ensure_ascii=False).replace("</", "<\\/")
    out_html = html.replace("__TICKETS_JSON__", json_payload)
    html_out_path = os.path.join(ROOT, "FreeWatch", "index.html")
    with open(html_out_path, "w", encoding="utf-8") as f:
        f.write(out_html)
    print(f"Wrote FreeWatch/index.html ({os.path.getsize(html_out_path):,} bytes)")

    # 3. FreeWatch/tickets_shortcuts.json (compact flat dict for offline Apple Shortcuts!)
    shortcuts_dict = {}
    for item in all_items:
        parts = []
        if item["note"]:
            parts.append(f"⚠ {item['note']}")
        if item["type"] == "ПЗ":
            parts.append(f"ОТВЕТ: {item['answer']}")
        parts.append(f"Условие: {item['question']}")
        parts.append("")
        parts.append(item["solution"])
        shortcuts_dict[item["id"]] = "\n".join(parts)

    sc_path = os.path.join(ROOT, "FreeWatch", "tickets_shortcuts.json")
    with open(sc_path, "w", encoding="utf-8") as f:
        json.dump(shortcuts_dict, f, ensure_ascii=False, indent=2)
    print(f"Wrote FreeWatch/tickets_shortcuts.json ({os.path.getsize(sc_path):,} bytes)")

    # Also write a compact searchable text index for Shortcuts keyword lookup
    sc_index_lines = [
        f"{item['id']} | {item['title']} | Отв: {item['answer']}"
        for item in all_items
    ]
    with open(os.path.join(ROOT, "FreeWatch", "tickets_index.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(sc_index_lines))

    # 4. FreeWatch/notes_pack/ (ready for Apple Notes on watchOS 26!)
    notes_dir = os.path.join(ROOT, "FreeWatch", "notes_pack")
    os.makedirs(notes_dir, exist_ok=True)
    groups = [
        ("01_ТЗ_1-19.txt", [x for x in all_items if x["type"] == "ТЗ" and x["num"] <= 19]),
        ("02_ТЗ_20-38.txt", [x for x in all_items if x["type"] == "ТЗ" and x["num"] >= 20]),
        ("03_ПЗ_1-32_Корни.txt", [x for x in all_items if x["type"] == "ПЗ" and 1 <= x["num"] <= 32]),
        ("04_ПЗ_33-58_Стереометрия.txt", [x for x in all_items if x["type"] == "ПЗ" and 33 <= x["num"] <= 58]),
        ("05_ПЗ_59-79_Фигуры_Векторы.txt", [x for x in all_items if x["type"] == "ПЗ" and 59 <= x["num"] <= 79]),
        ("06_ПЗ_80-100_Фигуры_Тригон.txt", [x for x in all_items if x["type"] == "ПЗ" and 80 <= x["num"] <= 100]),
    ]

    def format_txt_block(x):
        lines = [f"=== {x['id']}: {x['title']} ==="]
        if x["note"]:
            lines.append(f"⚠ {x['note']}")
        lines.append(f"Условие: {x['question']}")
        lines.append("")
        lines.append(x["solution"])
        if x["type"] == "ТЗ" and x["answer"]:
            lines.append(f"\n[Кратко]: {x['answer']}")
        return "\n".join(lines)

    for fname, grp in groups:
        with open(os.path.join(notes_dir, fname), "w", encoding="utf-8") as f:
            f.write("\n\n" + ("\n\n" + "-" * 28 + "\n\n").join(format_txt_block(x) for x in grp) + "\n")

    with open(os.path.join(notes_dir, "00_ВСЕ_БИЛЕТЫ_181.txt"), "w", encoding="utf-8") as f:
        f.write(("\n\n" + "=" * 28 + "\n\n").join(format_txt_block(x) for x in all_items) + "\n")

    # 5. Full SOLUTIONS_181.md + discrepancy summary
    md_lines = [
        "# ОУДП.01 Математика — Проверенные решения всех билетов (`181.docx`)",
        "",
        f"Всего заданий: **{len(all_items)}** (**38** теоретических ТЗ1–ТЗ38 и **100** практических ПЗ1–ПЗ100), рисунков/чертежей: **{sum(1 for x in all_items if x['diagram'])}**.",
        "",
        "## Найденные и исправленные ошибки в исходном `181.docx`",
        "",
    ]
    noted = [x for x in all_items if x["note"].strip()]
    for x in noted:
        md_lines.append(f"- **{x['id']}**: {x['note']}")
    md_lines += ["", "## Теоретические задания (ТЗ1–ТЗ38)", ""]
    for x in all_items:
        if x["type"] != "ТЗ":
            continue
        md_lines += [
            f"### {x['id']} — {x['title']}",
            "",
        ]
        if x["note"]:
            md_lines += [f"> ⚠ {x['note']}", ""]
        if x["diagram"]:
            md_lines += [f"![Чертёж {x['id']}](FreeWatch/diagrams/{x['diagram']}.svg)", ""]
        md_lines += [x["solution"], "", f"**Кратко:** {x['answer']}", ""]
    md_lines += ["## Практические задания (ПЗ1–ПЗ100)", ""]
    for x in all_items:
        if x["type"] != "ПЗ":
            continue
        md_lines += [
            f"### {x['id']} — {x['title']}",
            "",
            f"**Условие:** {x['question']}",
            "",
        ]
        if x["note"]:
            md_lines += [f"> ⚠ {x['note']}", ""]
        if x["diagram"]:
            md_lines += [f"![Чертёж {x['id']}](FreeWatch/diagrams/{x['diagram']}.svg)", ""]
        md_lines += [x["solution"], "", f"**Ответ:** `{x['answer']}`", ""]

    with open(os.path.join(ROOT, "SOLUTIONS_181.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))
    print(f"Wrote SOLUTIONS_181.md ({len(noted)} noted discrepancies)")

    # Write a copy of FreeWatch/index.html as WatchApp preview? No, keep clean.
    return 0 if issues == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
