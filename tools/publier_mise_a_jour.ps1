# Publie une mise a jour : IE3 Coop -> GitHub Release (les amis la recoivent au prochain lancement)
param([string]$Notes = 'Mise a jour IE3 Coop')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$app = Join-Path $root 'IE3_Coop_App'
$bin = Join-Path $root 'src\azahar-unified-source-2127.1\build\bin\Release'
$repo = (Get-Content (Join-Path $app 'update.cfg') -Raw).Trim()

# Prochaine version = derniere release + 1
$last = (gh release list --repo $repo --limit 1 --json tagName --jq '.[0].tagName') 2>$null
$n = 0
if ($last -match '^v(\d+)$') { $n = [int]$Matches[1] }
$tag = "v$($n + 1)"

# Dernier azahar.exe compile
if (Test-Path (Join-Path $bin 'azahar.exe')) { Copy-Item (Join-Path $bin 'azahar.exe') (Join-Path $app 'azahar.exe') -Force }
Set-Content -Path (Join-Path $app 'version.txt') -Value $tag -NoNewline

$stage = Join-Path $env:TEMP ("ie3coop_pub_" + [guid]::NewGuid().ToString('N'))
$dst = Join-Path $stage 'IE3_Coop_App'
New-Item -ItemType Directory -Path $dst | Out-Null
& robocopy $app $dst /E /XD (Join-Path $app 'user') /NFL /NDL /NJH /NJS /NP | Out-Null
New-Item -ItemType Directory -Path (Join-Path $dst 'user') | Out-Null
Set-Content -Path (Join-Path $dst 'user\LISEZ-MOI.txt') -Value 'Dossier des donnees (sauvegardes, reglages). Ne pas supprimer.'
$zip = Join-Path $stage 'IE3_Coop_App.zip'
Compress-Archive -Path $dst -DestinationPath $zip -CompressionLevel Optimal
Copy-Item $zip (Join-Path $root 'IE3_Coop_App.zip') -Force

gh release create $tag $zip --repo $repo --title "IE3 Coop $tag" --notes $Notes
Remove-Item -Recurse -Force $stage
Write-Host "Publie : $tag"
