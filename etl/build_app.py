"""Gera app/index.html embebendo os dados processados no template.

Uso: python3 etl/build_app.py [L17]
"""
import datetime
import json
import sys
from pathlib import Path

leg = (sys.argv[1] if len(sys.argv) > 1 else "L17").lower()
base = Path(__file__).parent.parent
tpl = (base / "app" / "template.html").read_text(encoding="utf-8")
data = (base / "data" / "processed" / f"iniciativas_{leg}.json").read_text(encoding="utf-8")
partidos = (base / "data" / "processed" / f"partidos_{leg}.json").read_text(encoding="utf-8")

out = (tpl.replace("__DATA__", data)
          .replace("__PARTIDOS__", partidos)
          .replace("__BUILD_DATE__", datetime.date.today().isoformat()))
dest = base / "app" / "index.html"
dest.write_text(out, encoding="utf-8")
print(f"OK: {dest} ({dest.stat().st_size/1e6:.1f} MB)")

# página de evolução (VIII–XVII), se os agregados existirem
evo_file = base / "data" / "processed" / "evolucao.json"
if evo_file.exists():
    tpl_evo = (base / "app" / "template_evolucao.html").read_text(encoding="utf-8")
    out_evo = (tpl_evo.replace("__EVO__", evo_file.read_text(encoding="utf-8"))
                      .replace("__BUILD_DATE__", datetime.date.today().isoformat()))
    dest_evo = base / "app" / "evolucao.html"
    dest_evo.write_text(out_evo, encoding="utf-8")
    print(f"OK: {dest_evo} ({dest_evo.stat().st_size/1e3:.0f} kB)")
