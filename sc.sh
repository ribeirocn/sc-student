#!/bin/sh
# Communications Security labs: start the lab environment (macOS / Linux).
#
#   ./sc.sh                    a shell in the lab container, this folder at /work
#   ./sc.sh python3 L1/l1.py   run one command in it
#   ./sc.sh update             download the latest environment and lab files
#                              (new labs, corrected handouts; your code is kept)
#
# Needs Docker. The first run downloads the environment (a few hundred MB):
# do it at home, not on the lab Wi-Fi.
IMAGE="${SC_IMAGE:-ghcr.io/ribeirocn/sc-student:latest}"
cd "$(dirname "$0")" || exit 1

USER_OPT=""
if [ "$(uname -s)" = "Linux" ]; then
  USER_OPT="--user $(id -u):$(id -g) -e HOME=/tmp"   # files you create stay yours
fi

if [ "${1:-}" = "update" ]; then
  docker pull "$IMAGE" || exit 1
  # shellcheck disable=SC2086
  exec docker run --rm $USER_OPT -v "$PWD":/work "$IMAGE" sc-init
fi

# shellcheck disable=SC2086
exec docker run -it --rm \
  --add-host=host.docker.internal:host-gateway \
  $USER_OPT \
  -e SC_HOST -e SC_GROUP -e SC_TOKEN \
  -v "$PWD":/work -w /work \
  "$IMAGE" "$@"
