param(
    [string]$Gpu = "L4",
    [string]$Session = "ytstudio_proof",
    [string]$OutDir = "out"
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Proof = Join-Path $Root "episodes\karansebes_1788\proof_10s"
$OutPath = Join-Path $Root $OutDir
New-Item -ItemType Directory -Force -Path $OutPath | Out-Null

Write-Host "1. Creating Colab $Gpu session '$Session'..."
colab new -s $Session --gpu $Gpu

try {
    Write-Host "2. Uploading pipeline & 10s proof plan (<35 KB total)..."
    colab upload -s $Session (Join-Path $Root "pipeline\studio\flipbook_engine.py") /content/flipbook_engine.py
    colab upload -s $Session (Join-Path $Root "pipeline\studio\forge_from_shots_colab.py") /content/forge_from_shots_colab.py
    colab upload -s $Session (Join-Path $Proof "proof_plan_10s.json") /content/proof_plan_10s.json
    colab upload -s $Session (Join-Path $Proof "proof_timeline_10s.json") /content/proof_timeline_10s.json
    colab upload -s $Session (Join-Path $Proof "proof_shots_10s.json") /content/proof_shots_10s.json

    Write-Host "3. Rendering 240 frames (24fps acting + living PBR world)..."
    colab exec -s $Session --timeout 0 -f (Join-Path $Proof "run_proof_10s_colab.py")

    Write-Host "4. Downloading proof_10s_1080p.mp4 & qa_proof_10s.jpg to $OutPath..."
    colab download -s $Session /content/proof_10s_1080p.mp4 (Join-Path $OutPath "proof_10s_1080p.mp4")
    colab download -s $Session /content/qa_proof_10s.jpg (Join-Path $OutPath "qa_proof_10s.jpg")
}
finally {
    Write-Host "5. Stopping Colab session '$Session'..."
    colab stop -s $Session
}
Write-Host "DONE! Check $OutPath\proof_10s_1080p.mp4 and $OutPath\qa_proof_10s.jpg"
