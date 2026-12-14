from pathlib import Path
import shutil
workspace = Path(r'C:\Users\DS\Desktop\20250533').resolve()
stale = (workspace / 'experiment' / 'docking').resolve()
if stale.parent != (workspace / 'experiment').resolve() or stale == workspace:
    raise RuntimeError(f'Unexpected cleanup target: {stale}')
if stale.exists():
    shutil.rmtree(stale)
for name in ['inspect_structure.py','check_proxy_names.py','check_docker_proxy.py','read_cua_docs.py']:
    p = workspace / 'experiment' / name
    if p.exists(): p.unlink()
print('removed obsolete generated docking folder and temporary diagnostics')
