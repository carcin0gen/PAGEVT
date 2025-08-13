# export_figs.py
# Ejecuta tu script (vt_extempo.py), recolecta todas las figuras Plotly y guarda figs.json
# Úsalo en Colab o localmente (asegúrate de que tus datos se carguen correctamente).

import json, runpy, types, sys, re
from datetime import datetime

try:
    import plotly.graph_objects as go
    import plotly.io as pio
except Exception as e:
    raise SystemExit("Necesitas instalar plotly: pip install plotly") from e

SRC = "vt_extempo.py"
OUT = "figs.json"

# Stubs mínimos para que Colab/notebook no interrumpa
if 'ipywidgets' not in sys.modules:
    mod = types.ModuleType("ipywidgets")
    class Dummy:
        def __init__(self, *a, **k): pass
        def on_change(self, *a, **k): pass
        def observe(self, *a, **k): pass
        def __call__(self, *a, **k): return self
    mod.widgets = mod
    for name in ["Dropdown","IntSlider","FloatSlider","HTML","Output","VBox","HBox","interactive"]:
        setattr(mod, name, Dummy)
    sys.modules["ipywidgets"] = mod

if 'google' not in sys.modules:
    google = types.ModuleType("google")
    sys.modules['google'] = google
else:
    google = sys.modules['google']
colab = sys.modules.get('google.colab', types.ModuleType("google.colab"))
class OutputStub:
    def enable_custom_widget_manager(self): return None
setattr(colab, "output", OutputStub())
class FilesStub:
    def upload(self): return {}
setattr(colab, "files", FilesStub())
sys.modules['google.colab'] = colab
setattr(google, 'colab', colab)

# Limpiar magics de notebook para ejecutar como script
with open(SRC, "r", encoding="utf-8") as f:
    code = f.read()

clean_lines = []
for line in code.splitlines():
    if line.strip().startswith(("!", "%")) or "get_ipython(" in line:
        continue
    clean_lines.append(line)
clean_code = "\n".join(clean_lines)

# Ejecutar y recolectar figuras
ns = {"__name__":"__main__"}
exec(compile(clean_code, SRC, "exec"), ns, ns)

def is_fig(o):
    try: return isinstance(o, go.Figure)
    except: return False

collected = []
def walk(name, obj):
    if is_fig(obj):
        collected.append((name, obj))
    elif isinstance(obj, (list, tuple, set)):
        for i, it in enumerate(obj):
            walk(f"{name}[{i}]", it)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            walk(f"{name}.{k}", v)

for k, v in ns.items():
    walk(k, v)

seen=set(); figs=[]
for n, f in collected:
    if id(f) in seen: continue
    seen.add(id(f))
    title = (f.layout.title.text if getattr(f.layout, "title", None) and getattr(f.layout.title, "text", None) else n)
    # basic analysis bullets
    bullets = [f"Trazas: {len(f.data)}"]
    figs.append({
        "id": f"fig_{len(figs)+1}",
        "title": title or f"Figura {len(figs)+1}",
        "json": pio.to_json(f, validate=False),
        "analysis": bullets,
    })

if not figs:
    raise SystemExit("No se encontraron figuras Plotly. Asegúrate de crear objetos go.Figure asignados a variables.")

payload = { "generated": datetime.now().isoformat(), "figures": figs }
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False)

print(f"Listo: se guardó {OUT} con {len(figs)} figuras.")
