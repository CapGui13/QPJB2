"""Generate exact offline HTML preview; runtime files are inlined unchanged."""
from pathlib import Path
import sys,hashlib
p=Path(__file__).resolve().parent.parent
h=(p/'index.html').read_text()
for f in ('qpjb-design-tokens.css','style.css'):
 s=(p/f).read_text();assert '</style' not in s.lower()
 token='<link rel="stylesheet" href="'+f+'">'
 assert h.count(token)==1;h=h.replace(token,'<style>'+s+'</style>')
for f in ('data.js','app.js'):
 s=(p/f).read_text();assert '</script' not in s.lower()
 token='<script src="'+f+'"></script>'
 assert h.count(token)==1;h=h.replace(token,'<script>'+s+'</script>')
out=Path(sys.argv[1]);out.write_text(h)
print(out, out.stat().st_size, hashlib.sha256(out.read_bytes()).hexdigest())
