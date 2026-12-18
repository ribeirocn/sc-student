# Communications Security labs: start the lab environment (Windows PowerShell).
#
#   .\sc.ps1                    a shell in the lab container, this folder at /work
#   .\sc.ps1 python3 L1/l1.py   run one command in it
#   .\sc.ps1 update             download the latest environment and lab files
#                               (new labs, corrected handouts; your code is kept)
#
# If Windows refuses to run scripts, start it as:
#   powershell -ExecutionPolicy Bypass -File .\sc.ps1
#
# Needs Docker Desktop. The first run downloads the environment (a few hundred
# MB): do it at home, not on the lab Wi-Fi.
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Cmd)

$Image = if ($env:SC_IMAGE) { $env:SC_IMAGE } else { "ghcr.io/ribeirocn/sc-student:latest" }
Set-Location $PSScriptRoot

if ($Cmd.Count -ge 1 -and $Cmd[0] -eq "update") {
    docker pull $Image
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    docker run --rm -v "${PWD}:/work" $Image sc-init
    exit $LASTEXITCODE
}

docker run -it --rm `
    --add-host=host.docker.internal:host-gateway `
    -e SC_HOST -e SC_GROUP -e SC_TOKEN `
    -v "${PWD}:/work" -w /work `
    $Image @Cmd
exit $LASTEXITCODE
