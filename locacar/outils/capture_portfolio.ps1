# Compile LocaCar, lance l'emulateur, installe l'app et prend les captures pour le portfolio.
param([switch]$SkipBuild)
$ErrorActionPreference = "Continue"
$proj = (Resolve-Path "$PSScriptRoot\..").Path
$out  = "$proj\captures"
New-Item -ItemType Directory -Force $out | Out-Null
Start-Transcript -Path "$out\log.txt" -Force | Out-Null

$sdk = "$env:LOCALAPPDATA\Android\Sdk"
$adb = "$sdk\platform-tools\adb.exe"
$emu = "$sdk\emulator\emulator.exe"

# --- JDK d'Android Studio ---
if (-not $env:JAVA_HOME -or -not (Test-Path "$env:JAVA_HOME\bin\java.exe")) {
    $cands = @("C:\Program Files\Android\Android Studio\jbr", "$env:LOCALAPPDATA\Programs\Android Studio\jbr", "C:\Program Files\Android\Android Studio1\jbr")
    $cands += (Get-ChildItem "C:\Program Files\Android","$env:LOCALAPPDATA\Programs" -Directory -ErrorAction SilentlyContinue | ForEach-Object { "$($_.FullName)\jbr" })
    foreach ($c in $cands) { if (Test-Path "$c\bin\java.exe") { $env:JAVA_HOME = $c; break } }
}
Write-Host "JAVA_HOME = $env:JAVA_HOME"

# --- Build ---
Set-Location $proj
if (-not $SkipBuild) {
    & .\gradlew.bat assembleDebug --console=plain
    if ($LASTEXITCODE -ne 0) { Write-Host "=== BUILD FAILED ==="; Stop-Transcript; exit 1 }
}
$apk = "$proj\app\build\outputs\apk\debug\app-debug.apk"

# --- Emulateur ---
$running = & $adb devices | Select-String "emulator-\d+\s+device"
if (-not $running) {
    $avd = & $emu -list-avds | Select-Object -First 1
    Write-Host "Demarrage de l'AVD $avd"
    Start-Process $emu -ArgumentList "-avd", $avd
    & $adb wait-for-device
    do { Start-Sleep 3; $b = (& $adb shell getprop sys.boot_completed) } until ("$b".Trim() -eq "1")
    Start-Sleep 8
}
& $adb shell input keyevent 82 | Out-Null
& $adb shell settings put global window_animation_scale 0
& $adb shell settings put global transition_animation_scale 0
& $adb shell settings put global animator_duration_scale 0

& $adb install -r $apk
& $adb shell pm clear com.example.locacar | Out-Null

$size = (& $adb shell wm size | Select-Object -Last 1) -replace '.*:\s*', ''
$W = [int]($size.Split('x')[0]); $H = [int]($size.Split('x')[1])
Write-Host "Ecran $W x $H"

function Shot($name) {
    Start-Sleep -Milliseconds 1500
    & $adb shell screencap -p /sdcard/shot.png
    & $adb pull /sdcard/shot.png "$out\$name.png" | Out-Null
    Write-Host "Capture : $name"
}
function Dump {
    & $adb shell uiautomator dump /sdcard/ui.xml | Out-Null
    & $adb pull /sdcard/ui.xml "$env:TEMP\ui.xml" | Out-Null
    [xml](Get-Content "$env:TEMP\ui.xml" -Raw -Encoding UTF8)
}
function TapNode($n, $label) {
    if (-not $n) { Write-Host "INTROUVABLE : $label"; return }
    $m = [regex]::Match($n.bounds, '\[(\d+),(\d+)\]\[(\d+),(\d+)\]')
    $cx = [int](([int]$m.Groups[1].Value + [int]$m.Groups[3].Value) / 2)
    $cy = [int](([int]$m.Groups[2].Value + [int]$m.Groups[4].Value) / 2)
    & $adb shell input tap $cx $cy
    Start-Sleep -Milliseconds 1500
}
function TapText($t) { $x = Dump; TapNode ($x.SelectNodes("//node") | Where-Object { $_.text -like "*$t*" -or $_.'content-desc' -like "*$t*" } | Select-Object -First 1) $t }
function TapId($id) { $x = Dump; TapNode ($x.SelectNodes("//node") | Where-Object { $_.'resource-id' -eq $id } | Select-Object -First 1) $id }
function Swipe-Up { & $adb shell input swipe ([int]($W/2)) ([int]($H*0.78)) ([int]($W/2)) ([int]($H*0.25)) 400; Start-Sleep 1 }
$P = "com.example.locacar:id"

# 1. Connexion
& $adb shell am start -n com.example.locacar/.LoginActivity | Out-Null
Start-Sleep 3
Shot "L01_login"
TapId "$P/etEmail";    & $adb shell input text "habib.slimani@esprit.tn"
TapId "$P/etPassword"; & $adb shell input text "locacar2026"
& $adb shell input keyevent 111
TapId "$P/cbRemember"
Shot "L02_login_rempli"
TapId "$P/btnLogin"
Start-Sleep 2
Shot "L03_catalogue"

# 2. Filtre par categorie
TapText "SUV"
Shot "L04_filtre_suv"
TapText "Tous"

# 3. Detail + reservation
TapText "Golf"
Shot "L05_detail"
Swipe-Up
Shot "L06_detail_dates"
TapId "$P/boxEnd"
Shot "L07_datepicker"
& $adb shell input keyevent 4
Start-Sleep 1
TapId "$P/btnBook"
Shot "L08_confirmation"
TapId "android:id/button1"
Start-Sleep 1
Shot "L09_reservations_toast"

# 4. Deuxieme reservation
& $adb shell input keyevent 4
Start-Sleep 1
TapText "Tucson"
Swipe-Up
TapId "$P/btnBook"
TapId "android:id/button1"
Start-Sleep 3
Shot "L10_mes_reservations"

# 5. Annulation (appui long) -> dialogue
$x = Dump
$n = $x.SelectNodes("//node") | Where-Object { $_.'resource-id' -eq "$P/tvCar" } | Select-Object -Last 1
if ($n) { $m = [regex]::Match($n.bounds, '\[(\d+),(\d+)\]\[(\d+),(\d+)\]'); & $adb shell input swipe $m.Groups[1].Value $m.Groups[2].Value $m.Groups[1].Value $m.Groups[2].Value 900 }
Shot "L11_annulation"
& $adb shell input keyevent 4

# 6. Vehicule indisponible + menu + intent implicite
& $adb shell input keyevent 4
Start-Sleep 1
Swipe-Up
Shot "L12_catalogue_bas"
$x = Dump
$n = $x.SelectNodes("//node") | Where-Object { $_.'content-desc' -match "More options|Plus d'options|options" } | Select-Object -First 1
TapNode $n "menu"
Shot "L13_menu"
TapText "agence"
Start-Sleep 2
Shot "L14_appel_agence"
& $adb shell input keyevent 4
Start-Sleep 1

# 7. Persistance : relancer l'app -> e-mail memorise
& $adb shell am force-stop com.example.locacar
& $adb shell am start -n com.example.locacar/.LoginActivity | Out-Null
Start-Sleep 3
Shot "L15_login_memorise"

# 8. Contenu de la base SQLite (preuve de persistance)
& $adb shell "run-as com.example.locacar ls -l databases shared_prefs" | Out-File "$out\L_fichiers_app.txt" -Encoding utf8
& $adb shell "run-as com.example.locacar cat shared_prefs/LocaCarPrefs.xml" | Out-File "$out\L_shared_prefs.txt" -Encoding utf8
& $adb exec-out "run-as com.example.locacar cat databases/locacar.db" > "$out\locacar_raw.txt"
& $adb shell "run-as com.example.locacar cat databases/locacar.db" | Out-Null
cmd /c "`"$adb`" exec-out run-as com.example.locacar cat databases/locacar.db > `"$out\locacar.db`""
Remove-Item "$out\locacar_raw.txt" -ErrorAction SilentlyContinue

Write-Host "=== TERMINE ==="
Stop-Transcript
