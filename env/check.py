#!/usr/bin/env python3
"""sc-check: is everything ready for the labs?

Run it inside the lab environment (`sc-check`) or with a local Python
(`python3 env/check.py`, from the sc-student folder).
"""

import importlib
import os
import platform
import socket
import sys
from pathlib import Path

ok = True


def line(good: bool, what: str, detail: str = "", optional: bool = False) -> None:
    global ok
    ok &= good or optional
    mark = "ok" if good else ("--" if optional else "!!")
    print(f"  [{mark}] {what}{(': ' + detail) if detail else ''}")


print(f"Python {platform.python_version()} on {platform.system()} {platform.machine()}"
      f"{' (lab container)' if os.environ.get('SC_IN_CONTAINER') else ''}")
line(sys.version_info >= (3, 10), "Python 3.10 or later")

for mod, pkg, needed in [("Crypto", "pycryptodome", True), ("PIL", "pillow", False),
                         ("fpylll", "fpylll", False)]:
    try:
        m = importlib.import_module(mod)
        line(True, pkg, getattr(m, "__version__", "installed"))
    except Exception as e:  # ImportError, or a wrong-architecture binary
        line(False, pkg, f"not usable ({type(e).__name__})"
             + ("" if needed else " - only needed in some labs; the lab container has it"),
             optional=not needed)

# credentials: environment variables or sc.env next to sclient.py
here = Path.cwd()
for d in (here, here.parent, Path(__file__).resolve().parent.parent):
    if (d / "sclient.py").exists():
        sys.path.insert(0, str(d))
        break
try:
    import sclient
    cfg = sclient.settings()
    missing = [k for k in ("SC_HOST", "SC_GROUP", "SC_TOKEN") if not cfg.get(k)]
    line(not missing, "sc.env / SC_* settings", f"missing {', '.join(missing)}" if missing
         else f"group {cfg['SC_GROUP']}, server {cfg['SC_HOST']}")
    if not missing:
        try:
            o = sclient.Oracle.from_env("L0")
            o.close()
            line(True, "lab server", f"logged in to {cfg['SC_HOST']} as {cfg['SC_GROUP']}")
        except RuntimeError as e:
            # the server answered: a lab that is not open now still checks the token first
            msg = str(e).removeprefix("login failed: ")
            good = "bad group or token" not in msg
            line(good, "lab server", f"reached {cfg['SC_HOST']}, group and token accepted ({msg.removeprefix('ERR ')})"
                 if good else f"{msg}: check SC_GROUP and SC_TOKEN in sc.env")
        except Exception as e:
            line(False, "lab server", str(e).split(" Check")[0])
except ImportError:
    line(False, "sclient.py", "run this from your sc-student folder")

print("\nAll good." if ok else "\nFix the lines marked !! (see README.md, 'Setup').")
if ok and not os.environ.get("SC_IN_CONTAINER"):
    print("(Lines marked -- are optional outside the lab container.)")
sys.exit(0 if ok else 1)
