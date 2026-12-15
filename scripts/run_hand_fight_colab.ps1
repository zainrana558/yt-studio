param(
    [string]$Gpu = "L4",
    [string]$Session = "ytstudio_fight_l4",
    [string]$OutDir = "out"
)
$ErrorActionPreference = "Stop"
$Colab = "C:\Users\PMYLS\AppData\Roaming\Python\Python314\Scripts\colab.exe"
$Root = Split-Path -Parent $PSScriptRoot
$Ep = Join-Path $Root "episodes\hand_fight_10s"
$Studio = Join-Path $Root "pipeline\flipbook_rig\studio"
$OutPath = Join-Path $Root $OutDir
New-Item -ItemType Directory -Force -Path $OutPath | Out-Null

Write-Host "1. Creating Colab $Gpu session '$Session'..."
& $Colab new -s $Session --gpu $Gpu
Start-Sleep -Seconds 6
try { & $Colab drivemount -s $Session } catch { Write-Host "Drive mount skipped (non-fatal)" }

try {
    Write-Host "2. Uploading tiny updated studio scripts & plans (<60 KB total)..."
    & $Colab upload -s $Session (Join-Path $Studio "motions.py") /content/motions.py
    & $Colab upload -s $Session (Join-Path $Studio "scene.py") /content/scene.py
    & $Colab upload -s $Session (Join-Path $Studio "sheets.py") /content/sheets.py
    & $Colab upload -s $Session (Join-Path $Studio "library\looks\crimson_brawler.json") /content/crimson_brawler.json
    & $Colab upload -s $Session (Join-Path $Studio "library\looks\cobalt_striker.json") /content/cobalt_striker.json
    & $Colab upload -s $Session (Join-Path $Studio "scenes\hand_fight_10s.json") /content/hand_fight_10s.json
    & $Colab upload -s $Session (Join-Path $Ep "director_plan.json") /content/director_plan.json
    & $Colab upload -s $Session (Join-Path $Ep "shots_bg.json") /content/shots_bg.json
    & $Colab upload -s $Session (Join-Path $Root "pipeline\studio\build_director_audio.py") /content/build_director_audio.py

    Write-Host "3. Running Chatterbox-Turbo LoRA VO + 24fps flipbook_rig + Blender 4.2.3 Cycles 3D world + 4-stem mix..."
    & $Colab exec -s $Session --timeout 0 -f (Join-Path $Ep "run_hand_fight_full_colab.py")

    Write-Host "4. Downloading hand_fight_10s_1080p.mp4 & qa_hand_fight_10s.jpg to $OutPath..."
    & $Colab download -s $Session /content/hand_fight_10s_1080p.mp4 (Join-Path $OutPath "hand_fight_10s_1080p.mp4")
    & $Colab download -s $Session /content/qa_hand_fight_10s.jpg (Join-Path $OutPath "qa_hand_fight_10s.jpg")
}
finally {
    Write-Host "5. Stopping Colab session '$Session'..."
    & $Colab stop -s $Session
}
Write-Host "DONE! Check $OutPath\hand_fight_10s_1080p.mp4 and $OutPath\qa_hand_fight_10s.jpg"
