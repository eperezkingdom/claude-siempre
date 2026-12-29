# Crea (o quita) la tarea programada ClaudeSiempre. Consola de administrador.
# Uso: instala.ps1 [-Carpeta <donde trabaja Claude>]   |   instala.ps1 -Quitar
param([string]$Carpeta = $HOME, [switch]$Quitar)
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { 'Abra la consola como administrador'; exit 1 }
if ($Quitar) { Stop-ScheduledTask ClaudeSiempre -EA 0; Unregister-ScheduledTask ClaudeSiempre -Confirm:$false -EA 0; 'Tarea quitada'; exit 0 }
if (-not (Test-Path $Carpeta -PathType Container)) { "No existe la carpeta $Carpeta"; exit 1 }
if (Get-ScheduledTask ClaudeSiempre -EA 0) { 'La tarea ClaudeSiempre ya existe. Para rehacerla, corra antes: instala.ps1 -Quitar'; exit 1 }
$Carpeta = (Resolve-Path $Carpeta).Path.TrimEnd('\'); $d = "$HOME\.claude\claude-siempre"
New-Item -ItemType Directory -Force $d | Out-Null; Copy-Item "$PSScriptRoot\claude-siempre.ps1" $d -Force
$u = "$env:USERDOMAIN\$env:USERNAME"
$a = New-ScheduledTaskAction -Execute "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$d\claude-siempre.ps1`" -Carpeta `"$Carpeta`""
$t = (New-ScheduledTaskTrigger -AtStartup), (New-ScheduledTaskTrigger -AtLogOn -User $u)
$s = New-ScheduledTaskSettingsSet -ExecutionTimeLimit 0 -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask ClaudeSiempre -Action $a -Trigger $t -Settings $s -Principal (New-ScheduledTaskPrincipal -UserId $u -LogonType S4U) -EA Stop | Out-Null
Start-ScheduledTask ClaudeSiempre; 'ClaudeSiempre instalado y corriendo'
