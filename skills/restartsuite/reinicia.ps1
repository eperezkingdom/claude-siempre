# @restartsuite: reinicia Windows y deja anotada la conversación que hay que retomar.
# Uso: reinicia.ps1 -Sesion session_xxx [-Ensayo]      Necesita permisos de administrador y la tarea «ClaudeSiempre» (ver README).
param([Parameter(Mandatory)][string]$Sesion, [switch]$Ensayo)
$A = $PSScriptRoot; $pf = "$HOME\.claude\claude-siempre\pendiente.json"
if ($Sesion -notmatch '^session_\w+$') { 'sesion no valida'; exit 2 }
if (-not (Test-Path "$A\relevo.md") -or ((Get-Date) - (Get-Item "$A\relevo.md").LastWriteTime).TotalMinutes -gt 60) { 'falta un relevo.md reciente'; exit 3 }
if ((Get-ScheduledTask 'ClaudeSiempre' -EA 0).State -in $null, 'Disabled') { 'falta la tarea ClaudeSiempre'; exit 4 }
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { 'faltan permisos de administrador'; exit 5 }
if ($Ensayo) { 'listo para reiniciar'; exit 0 }
[IO.File]::WriteAllText($pf, "{`"sesion`":`"$Sesion`"}", (New-Object Text.UTF8Encoding $false))
# Permite que Windows entre a la cuenta y deje la pantalla bloqueada. claude-siempre.ps1 lo retira a los 5 minutos
$k = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System'
Set-ItemProperty $k DisableAutomaticRestartSignOn 0 -Type DWord
Set-ItemProperty $k AutomaticRestartSignOnConfig 1 -Type DWord
shutdown.exe /g /f /t 45 /d p:4:1
if ($LASTEXITCODE) {
    $c = $LASTEXITCODE; Remove-Item $pf -EA 0
    Remove-ItemProperty $k DisableAutomaticRestartSignOn, AutomaticRestartSignOnConfig -EA 0
    "NO reinicia ($c)"; exit 6
}
'reinicia en 45 segundos'
