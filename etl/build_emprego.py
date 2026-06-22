"""Gera app/emprego.html (transparência socioeconómica: trabalho e população)
embebendo data/processed/emprego_nacional.json no template. Espelha build_app.py.

Uso: python3 etl/build_emprego.py
"""
import datetime
from pathlib import Path

base = Path(__file__).parent.parent
tpl = (base / "app" / "template_emprego.html").read_text(encoding="utf-8")
data = (base / "data" / "processed" / "emprego_nacional.json").read_text(encoding="utf-8")

out = (tpl.replace("__DATA__", data)
          .replace("__BUILD_DATE__", datetime.date.today().isoformat()))
dest = base / "app" / "emprego.html"
dest.write_text(out, encoding="utf-8")
print(f"OK: {dest} ({dest.stat().st_size/1e3:.0f} kB)")
