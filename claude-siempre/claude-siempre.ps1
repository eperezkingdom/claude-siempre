# Mantiene `claude remote-control` abierto: si se cierra o el equipo reinicia, lo vuelve a abrir. Revisa cada 60 s.
# Si @restartsuite dejó una conversación pendiente, retoma esa. Uso: claude-siempre.ps1 [-Carpeta <donde trabaja Claude>]
param([string]$Carpeta = $HOME)
$A = "$HOME\.claude\claude-siempre"; New-Item -ItemType Directory -Force $A | Out-Null; $pf = "$A\pendiente.json"; $kp = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System'
function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Add-Content "$A\registro.txt" -Encoding UTF8 }
$nuevo = $false; $mutex = New-Object Threading.Mutex($true, 'Global\ClaudeSiempre', [ref]$nuevo)
if (-not $nuevo) { exit 0 }
$exe = (Get-Command claude.exe -EA 0).Source
if (-not $exe) { $exe = "$env:APPDATA\npm\node_modules\@anthropic-ai\claude-code\bin\claude.exe" }
if (-not (Test-Path $exe)) { Log 'no encuentro claude.exe'; exit 1 }
Log "vigilante iniciado (pid $PID)"
while ($true) {
    try {
        $minutos = ((Get-Date) - (Get-CimInstance Win32_OperatingSystem).LastBootUpTime).TotalMinutes
        if ((Get-ItemProperty $kp).AutomaticRestartSignOnConfig -and -not (Test-Path $pf) -and $minutos -gt 5) {
            Remove-ItemProperty $kp DisableAutomaticRestartSignOn, AutomaticRestartSignOnConfig -EA 0; if (-not (Get-ItemProperty $kp).AutomaticRestartSignOnConfig) { Log 'retirado el permiso de entrada automatica' }
        }
        if (-not @(Get-CimInstance Win32_Process -Filter "Name='claude.exe'" | Where-Object { $_.CommandLine -match '\s(remote-control|rc)(\s|$)' }).Count) {
            $arg = 'remote-control'
            if (Test-Path $pf) {
                $j = Get-Content $pf -Raw | ConvertFrom-Json; $horas = ((Get-Date) - (Get-Item $pf).LastWriteTime).TotalHours
                Move-Item $pf "$A\usado.json" -Force
                if ($j.sesion -match '^session_\w+$' -and $horas -lt 4) { $arg += " --session-id $($j.sesion)"; Log "retomo $($j.sesion)" }
            }
            $p = Start-Process $exe $arg -WorkingDirectory $Carpeta -WindowStyle Minimized -PassThru
            Log "abierto claude remote-control (pid $($p.Id))"; Start-Sleep 20
        }
    } catch { Log "error: $($_.Exception.Message)" }
    Start-Sleep 60
}
