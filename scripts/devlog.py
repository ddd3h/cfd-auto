#!/usr/bin/env python3
from datetime import datetime
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
TEMPL = (ROOT / "dev" / "TEMPLATES" / "DEVLOG.md").read_text()
DATE = datetime.now().strftime("%Y-%m-%d")
WORK = ROOT / "dev" / "WORKLOG" / f"{DATE}.md"
AGG = ROOT / "dev" / "LOGBOOK.md"

if not WORK.parent.exists():
    WORK.parent.mkdir(parents=True, exist_ok=True)

if not WORK.exists():
    WORK.write_text(TEMPL.replace("<YYYY-MM-DD>", DATE))

# 追記: 引数をそのまま箇条書きで
msg = "\n\n## Quick Notes\n- " + "\n- ".join(sys.argv[1:]) + "\n"
with open(WORK, "a", encoding="utf-8") as f:
    f.write(msg)

# 集約ヘッダ更新
hdr = f"- {DATE}: 更新\n"
text = AGG.read_text() if AGG.exists() else "# LOGBOOK (aggregate)\n\n"
if hdr not in text:
    text += hdr
AGG.write_text(text)
print(f"Logged to {WORK}")
