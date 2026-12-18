# Communications Security labs: the student environment.
# Built from the root of the public repository github.com/ribeirocn/sc-student
# (docker build -f env/Dockerfile .) for linux/amd64 and linux/arm64 by its
# workflow, and published as ghcr.io/ribeirocn/sc-student. The student's own
# folder is mounted at /work; this repository's files ship in /opt/sc-student
# and are copied into that folder by sc-init (./sc.sh update).
FROM python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/ribeirocn/sc-student" \
      org.opencontainers.image.title="sc-student" \
      org.opencontainers.image.description="Communications Security (IST) lab environment: Python 3.12, pycryptodome, Pillow, fpylll, ipykernel (VS Code cells), OpenSSL. Start it with sc.sh (macOS/Linux) or sc.ps1 (Windows) from your sc-student folder; see the README in that folder."

RUN apt-get update \
 && apt-get install -y --no-install-recommends openssl curl netcat-openbsd ca-certificates less nano \
 && rm -rf /var/lib/apt/lists/*

# Prebuilt wheels only (--only-binary): every version below exists for both
# amd64 and arm64, so nothing is compiled, and a missing wheel fails loudly.
# ipykernel lets VS Code run "# %%" cells of a .py file interactively (Run Cell).
# Check both before changing a version:
#   pip download --only-binary=:all: --platform manylinux2014_aarch64 --python-version 312 <pkg>==<v>
RUN pip install --no-cache-dir --only-binary=:all: \
      "pycryptodome>=3.20" \
      "pillow>=10" \
      "cysignals==1.12.5" \
      "fpylll==0.6.4" \
      "ipykernel==7.4.0" \
      "pyzmq==27.3.0" \
 && python3 -c "import Crypto, PIL; from fpylll import IntegerMatrix, LLL; \
A = IntegerMatrix.random(10, 'qary', k=5, bits=10); LLL.reduction(A); print('libraries ok')" \
 && python3 -m ipykernel_launcher --help > /dev/null && echo "ipykernel ok"

COPY env/check.py /usr/local/bin/sc-check
COPY env/init.py /usr/local/bin/sc-init
RUN chmod +x /usr/local/bin/sc-check /usr/local/bin/sc-init

# The released labs: README, client, scripts, handouts, skeletons (see .dockerignore)
COPY . /opt/sc-student/

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    SC_IN_CONTAINER=1 \
    PS1="[sc-labs] \\w \\$ "

WORKDIR /work
CMD ["bash"]
