"""Descarrega os ficheiros JSON oficiais da Assembleia da República.

Uso:
    python3 etl/fetch.py [L17|L16] [pasta_destino]

Por omissão descarrega a L17 para data/raw/.
"""
import json
import sys
import urllib.request
from pathlib import Path

from config import LEGISLATURAS, HTTP_TIMEOUT, USER_AGENT


def fetch(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    print(f"  -> {dest.name} ...")
    with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as r:
        data = r.read()
    # valida que é JSON antes de gravar
    json.loads(data)
    dest.write_bytes(data)
    print(f"     {len(data)/1e6:.1f} MB OK")


def main() -> None:
    leg = sys.argv[1] if len(sys.argv) > 1 else "L17"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent.parent / "data" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    cfg = LEGISLATURAS[leg]
    print(f"A descarregar {cfg['nome']} ...")
    fetch(cfg["iniciativas"], out / f"iniciativas_{leg.lower()}.json")
    if "info_base" in cfg:
        fetch(cfg["info_base"], out / f"infobase_{leg.lower()}.json")


if __name__ == "__main__":
    main()
