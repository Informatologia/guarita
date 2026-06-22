"""Gera app/iefp.html (desemprego registado IEFP) a partir do template. Espelha build_app.py.
Uso: python3 etl/build_iefp.py
"""
import datetime
from pathlib import Path
base = Path(__file__).parent.parent
tpl = (base / "app" / "template_iefp.html").read_text(encoding="utf-8")
data = (base / "data" / "processed" / "iefp_2015.json").read_text(encoding="utf-8")
out = (tpl.replace("__DATA__", data).replace("__BUILD_DATE__", datetime.date.today().isoformat()))
dest = base / "app" / "iefp.html"
dest.write_text(out, encoding="utf-8")
print(f"OK: {dest} ({dest.stat().st_size/1e3:.0f} kB)")
