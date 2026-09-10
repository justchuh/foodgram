import json
import subprocess
import urllib.request as u
from pathlib import Path

REPO = r"D:/VS_Code projects/Foodgram/foodgram"
res = []

# Статус последних запусков Actions
try:
    r = u.urlopen(
        "https://api.github.com/repos/justchuh/foodgram/actions/runs?per_page=3",
        timeout=15,
    )
    data = json.loads(r.read())
    for run in data.get("workflow_runs", []):
        res.append(
            f"run #{run['run_number']} [{run['status']}/{run.get('conclusion')}] "
            f"branch={run['head_branch']} commit={run['head_sha'][:7]} "
            f"at {run['created_at']}"
        )
except Exception as e:
    res.append(f"API FAIL: {e}")

# Эндпоинты сервера
for name, url in [
    ("SERVER /", "http://158.160.199.92/"),
    ("SERVER /api/ingredients/", "http://158.160.199.92/api/ingredients/"),
]:
    try:
        resp = u.urlopen(url, timeout=10)
        res.append(f"{name}: HTTP {resp.status}")
    except Exception as e:
        res.append(f"{name}: FAIL {type(e).__name__}: {e}")

Path(r"C:/Users/armen/AppData/Local/Temp/fg_diag4.txt").write_text(
    "\n".join(res), encoding="utf-8"
)
print("written")
import subprocess
import urllib.request as u
from urllib.error import HTTPError
from pathlib import Path

REPO = r"D:/VS_Code projects/Foodgram/foodgram"
res = []

for name, url in [
    ("SERVER /", "http://158.160.199.92/"),
    ("SERVER /admin/login/", "http://158.160.199.92/admin/login/"),
    ("SERVER /api/", "http://158.160.199.92/api/"),
    ("SERVER /api/docs/", "http://158.160.199.92/api/docs/"),
    ("SERVER /static/admin/css/base.css", "http://158.160.199.92/static/admin/css/base.css"),
]:
    try:
        resp = u.urlopen(url, timeout=10)
        res.append(f"{name}: HTTP {resp.status}")
    except HTTPError as e:
        body = e.read()[:150].decode(errors="replace")
        res.append(f"{name}: HTTP {e.code} | body: {body!r}")
    except Exception as e:
        res.append(f"{name}: FAIL {type(e).__name__}: {e}")

subprocess.run(["git", "-C", REPO, "fetch", "origin"], capture_output=True)
log = subprocess.run(
    ["git", "-C", REPO, "log", "--oneline", "-5", "origin/dev"],
    capture_output=True, text=True,
)
res.append("--- origin/dev commits ---")
res.append(log.stdout)

conf = subprocess.run(
    ["git", "-C", REPO, "show", "origin/dev:infra/nginx.conf"],
    capture_output=True, text=True,
)
res.append("--- origin/dev infra/nginx.conf ---")
res.append(conf.stdout or conf.stderr)

res.append("--- локальный infra/nginx.conf ---")
res.append(Path(REPO + "/infra/nginx.conf").read_text(encoding="utf-8"))

Path(r"C:/Users/armen/AppData/Local/Temp/fg_diag3.txt").write_text(
    "\n".join(res), encoding="utf-8"
)
print("written")
import subprocess
import urllib.request as u
from pathlib import Path

res = []

r = subprocess.run(
    ["docker", "ps", "--format", "{{.Names}} | {{.Status}}"],
    capture_output=True, text=True,
)
res.append("DOCKER PS:")
res.append(r.stdout or "(empty)")

for name, url in [
    ("LOCAL", "http://localhost/api/ingredients/"),
    ("SERVER-IP", "http://158.160.199.92/api/ingredients/"),
    ("SERVER-DNS", "http://nam-namr.ddns.net/api/ingredients/"),
]:
    try:
        resp = u.urlopen(url, timeout=10)
        res.append(f"{name}: HTTP {resp.status}")
    except Exception as e:
        res.append(f"{name}: FAIL {type(e).__name__}: {e}")

Path(r"C:/Users/armen/AppData/Local/Temp/fg_diag2.txt").write_text(
    "\n".join(res), encoding="utf-8"
)
print("written")