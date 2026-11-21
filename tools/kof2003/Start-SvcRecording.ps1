param(
    [string]$Name = 'guile',
    [string]$Steps = (Join-Path $PSScriptRoot 'match/svc-guile-capture.tsv'),
    [string]$Mame = (Join-Path $env:USERPROFILE 'MAME/mame.exe')
)

# Records an SVC Chaos session with both players on the keyboard (manual-p1p2.cfg) and the P2 helper
# (match/svc_p2_bot.lua: J manual, K stand, L jump, I crouch, O block, H poke; U super, Y Exceed;
# Num 0 / Num . walk the capture list in -Steps). Everything goes to a new
# private/work/svc-guile/session-<time>/: the recording in inp/<Name>.inp and the helper's mode
# changes in bot.tsv. Replay it with match.mame_run --playback (add --debug for watchpoints).
$ErrorActionPreference = 'Stop'
$mameExe = Get-Item -LiteralPath $Mame
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$session = Join-Path $root ('private/work/svc-guile/session-{0:HHmmss}' -f (Get-Date))
foreach ($dir in 'inp', 'cfg', 'nvram') { New-Item -ItemType Directory -Force -Path (Join-Path $session $dir) | Out-Null }
$env:P2_LOG = Join-Path $session 'bot.tsv'
$env:P2_STEPS = $Steps   # the capture list: Num 0 next step, Num . back
$romPath = "$root/private/dumps/svc;$root/private/bios"

$mameArgs = @(
    'svc', '-bios', 'euro', '-noreadconfig', '-skip_gameinfo',
    '-rompath', ('"{0}"' -f $romPath),
    '-ctrlrpath', ('"{0}"' -f $PSScriptRoot), '-ctrlr', 'manual-p1p2',
    '-cfg_directory', ('"{0}"' -f (Join-Path $session 'cfg')),
    '-nvram_directory', ('"{0}"' -f (Join-Path $session 'nvram')),
    '-input_directory', ('"{0}"' -f (Join-Path $session 'inp')), '-record', "$Name.inp",
    '-autoboot_script', ('"{0}"' -f (Join-Path $PSScriptRoot 'match/svc_p2_bot.lua')),
    '-window', '-maximize', '-video', 'gdi'
)
Start-Process -FilePath $mameExe.FullName -WorkingDirectory $mameExe.DirectoryName -ArgumentList $mameArgs -Wait
Write-Host "Gravado em $session"
