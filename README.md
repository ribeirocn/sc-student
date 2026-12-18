# Communications Security — Lab classes

Each lab is a set of small attacks against **oracles**: network services that run
on the lab server (one server and one port for every lab). You talk to them from your own laptop with Python,
using the small client in this folder (`sclient.py`). This folder is all you
need: the handouts (`handout.pdf`) are in `L0/`, `L1/`, …, next to the code skeletons. Every group has its own
keys, so every group has different ciphertexts and different flags.

## How a lab works

Every lab is done **in class**, during your shift: aim to submit its flag
before you leave. We are there to help, so this is the time to ask. Before the
oral you only write your notes (`Lx.md`, see "Submission and oral").

A lab opens for your group when your shift starts. If you do not finish in
class, see "Late flags" below.

**Every group gets its own variant** of each lab: different texts, formats,
parameters or algorithms, shown when you log in (and with `info`). Code from
another group, another shift or a previous year will not work on yours
without understanding it well enough to adapt it, and the oral asks about
what was specific to your variant. Discussing ideas with other groups is
fine; copying code is not, and it will not save you at the oral.

## Setup (once, at home, before L0)

### 1. The lab environment (recommended): Docker

Everything the labs need (Python, pycryptodome, Pillow, fpylll, OpenSSL) comes
ready in one container image, the same for every laptop: Intel or Apple
Silicon, macOS, Windows or Linux. The image also carries the lab files
themselves. You only need Docker
([Docker Desktop](https://www.docker.com/products/docker-desktop/) on macOS and
Windows).

**First time** (if you got these files from the image, you already did this):
in an empty folder, e.g. `sc-student`,

```
docker run --rm -v "$PWD":/work ghcr.io/ribeirocn/sc-student sc-init                        # macOS
docker run --rm --user $(id -u):$(id -g) -v "$PWD":/work ghcr.io/ribeirocn/sc-student sc-init  # Linux
docker run --rm -v "${PWD}:/work" ghcr.io/ribeirocn/sc-student sc-init                      # Windows PowerShell
```

It downloads the environment (a few hundred MB: **do it at home**, not on the
lab Wi-Fi) and puts the lab files in the folder.

**Every week:**

```
./sc.sh update            # macOS/Linux (Windows: .\sc.ps1 update)
./sc.sh                   # a shell in the environment; this folder is /work
sc-check                  # inside it: everything ready?
```

`update` brings the new lab of the week and any corrected handouts. **It never
overwrites your code**: a skeleton (`L1/l1.py`, …) is only copied if you do not
have it yet, and files you created are not touched. (Handouts and `README.md`
are replaced by the latest version, so do not write your notes in them.)

On Windows, if scripts are blocked:
`powershell -ExecutionPolicy Bypass -File .\sc.ps1`.

Inside the environment you are in this folder: run `python3 L1/l1.py`,
`python3 sclient.py L1`, etc. Edit the files with your usual editor on your
own computer; the container sees the changes. `exit` leaves it. To run one
command directly: `./sc.sh python3 L1/l1.py`.

**VS Code:** open this folder, install the *Dev Containers* extension and choose
*Reopen in Container*: the editor and its terminal then run inside the lab
environment.

**Trying things step by step (VS Code).** The skeletons are split into cells by
`# %%` lines. Click *Run Cell* above a cell (or press Shift+Enter inside it): it
runs in an *Interactive* panel that keeps its variables, like a Jupyter
notebook. Run the *Setup* cell first. Then type commands at the bottom of the
panel and see the answers at once, for example:

```python
o = Oracle.from_env("L4")    # connect and log in to L4 (settings from sc.env)
o.welcome                    # your group's variant
o.cmd("info")                # any oracle command; returns the answer's lines
```

Running a task's cell only defines its function: call it, e.g. `attack()`. The
file is still a normal script, so `python3 L4/l4.py` runs everything from start
to end. If the server closes an idle connection, run the `Oracle.from_env` line
again. In the container this works out of the box. With your own Python, it
needs `pip install ipykernel` and VS Code's *Jupyter* extension.

Only one laptop per group needs to work; still, try to get it running on
all three.

### 2. Your settings: `sc.env`

Copy `sc.env.example` to `sc.env` (same folder) and fill it in:

```
SC_HOST=<lab server, given in class>
SC_GROUP=G03
SC_TOKEN=1a2b3c4d
```

(All labs use port 5000. If we ever announce another port, add `SC_PORT=...`.)

Your group gets its id and token in L0. Keep the token inside your group.
Every tool in this folder reads `sc.env`, in or out of the lab environment.

### 3. Without Docker: your own Python

Most labs also work with a local Python 3.10+. Get the lab files from
https://github.com/ribeirocn/sc-student (Code > Download ZIP; download it again
each week for the new lab, and copy over only the new folders), then:

```
python3 -m pip install pycryptodome pillow
python3 env/check.py
```

Notes, if `check.py` complains:

- The package is called **pycryptodome**, but Python imports it as **`Crypto`**.
  Do **not** install `crypto` (an unrelated package that, on macOS, can clash with
  `Crypto`) or `pycrypto` (abandoned). If you did: `python3 -m pip uninstall crypto
  pycrypto`, then `python3 -m pip install --force-reinstall pycryptodome`.
- Use `python3 -m pip`, not plain `pip`, so packages go into the Python you run
  (with Anaconda and other Pythons side by side, plain `pip` may install into
  another one). On Windows, use `py` instead of `python3`.
- "incompatible architecture" (Mac): the package was installed for Intel. Run
  `python3 -m pip install --force-reinstall --no-cache-dir pycryptodome pillow`
  from a terminal that is not running under Rosetta (`arch` prints `arm64`).
- Some labs (L7, L10) need tools that are hard to install locally: use the lab
  environment for those.

## Talking to an oracle

You choose the lab when you log in. By hand (logs you in to L1, shows your
variant, then type `help`):

```
python3 sclient.py L1
```

(Underneath, the client sends `login L1 <group> <token>`; with `nc` you can type
that yourself.) From Python, with the client in this folder:

```python
from sclient import Oracle
o = Oracle.from_env("L1")        # connects and logs in to lab L1
print(o.welcome)                 # what the lab is, with your group's variant
print(o.task("A1"))              # in labs with several tasks (L2: A1, A2): one task's lines
print(o.cmd("help"))             # list of response lines
c = o.one("ciphertexts")         # first line of the response
rs = o.cmds(["enc 00", "enc 01"])  # many commands in one batch
```

Every command is a network round trip. When an attack needs thousands of
queries, send them in batches with `o.cmds(...)`: a batch of 256 commands
costs about as much as one.

## Flags

When an attack works, the oracle reveals a flag `SC{16 hex digits}`. Submit it
**immediately** to the same oracle with `submit SC{...}`: the oracle checks it and
records the time. This is how we see in class who is stuck.

### Late flags

If you did not finish in class, you may finish at home: after your shift the
lab stays open, and flags are still accepted **until the oral** that covers the
lab. They are recorded as **overdue** (the oracle says so when you log in and
when you submit), and the oral will look at overdue work more closely, since it
was not done in the lab. It is still worth finishing: every lab builds on the
previous ones. Before your shift starts, and after the oral, the lab is closed.

## Submission and oral

Labs are discussed in **four oral sessions**: L1–L3, L4–L5, L6–L8 and L9–L11
(L0, the setup week, is not graded). Before each oral, submit **one zip per group** on
the school's system containing:

```
GROUP.txt          your group id, e.g. G03
flags.txt          one line per flag, named as the oracle confirmed it:
                   L1 SC{...}    L2-A1 SC{...}    L2-A2 SC{...}
L1/  L2/  L3/      your code (it must run against the oracles)
L1.md L2.md L3.md  one page per lab: what the attack does, why it works,
                   and how the system should have been built instead
```

The oral is where the grade is decided: every member of the group must be able
to explain every attack in the zip.

**Rules:** attack only the lab oracles, only with your group's credentials.
These techniques are illegal against systems you are not authorised to test.
