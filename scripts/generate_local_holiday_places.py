from html import unescape
from pathlib import Path
import json
import re


ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "tmp_bayern_himmelfahrt.html").read_text(encoding="utf-8", errors="replace")
rows = re.findall(r"<tr>\s*<td[^>]*>(.*?)<br/>(\d+)</td>\s*<td[^>]*>(.*?)</td>\s*<td[^>]*>(.*?)</td>\s*<td[^>]*[^>]*>\s*(ja|nein)\s*</td>", source, re.S | re.I)


def clean(value):
    value = re.sub(r"<[^>]+>", "", value)
    return re.sub(r"\s+", " ", unescape(value)).strip().rstrip(",")


bavaria = [
    {"name": clean(name), "district": clean(district), "id": key, "assumptionDay": flag.lower() == "ja"}
    for name, key, district, _region, flag in rows
]
if len(bavaria) < 1500:
    raise SystemExit(f"Expected complete Bavarian municipality list, got {len(bavaria)} rows")

saxony = [
    "Königswartha", "Luga", "Luppa", "Luttowitz", "Neschwitz", "Prischwitz", "Puschwitz", "Radibor",
    "Salzenforst-Bolbritz", "Saritsch", "Sdier", "Dörgenhausen", "Dubring", "Hoske", "Kotten",
    "Sollschwitz", "Spohla", "Wittichenau", "Crostwitz", "Nebelschütz", "Ostro", "Panschwitz-Kuckau",
    "Ralbitz", "Räckelwitz", "Rosenthal",
]

payload = (
    "(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;"
    "else root.LocalHolidayPlaces=api})(typeof globalThis!=='undefined'?globalThis:this,function(){\n"
    f"  const BAVARIA={json.dumps(bavaria, ensure_ascii=False, separators=(',', ':'))};\n"
    f"  const SAXONY={json.dumps(saxony, ensure_ascii=False, separators=(',', ':'))};\n"
    "  const byId=id=>BAVARIA.find(place=>place.id===String(id||''))||null;\n"
    "  return {BAVARIA,SAXONY,byId};\n"
    "});\n"
)
(ROOT / "static" / "local-holiday-places.js").write_text(payload, encoding="utf-8")
print(f"Generated {len(bavaria)} Bavarian municipalities and {len(saxony)} Saxon localities")
