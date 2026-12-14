# yt-studio, full updated copy

This is the whole repo with all 8 updates applied (the flipbook studio,
the Antigravity skill at .agent/skills/flipbook-animator, and the path fixes).
It has no .git folder, so it isn't linked to GitHub yet.

## Use it as is (Colab)

    from google.colab import drive; drive.mount('/content/drive')
    !unzip -q /content/drive/MyDrive/yt-studio-full.zip -d /content/drive/MyDrive/
    %cd /content/drive/MyDrive/yt-studio

## Link it to GitHub without conflicts

Run this inside the unzipped folder. It connects to GitHub and shows the
updates as changes on top of GitHub main:

    !git init -q
    !git remote add origin https://github.com/zainrana558/yt-studio
    !git fetch -q origin main
    !git reset -q origin/main          # keeps these files, only links history
    !git checkout -b flipbook-studio
    !git status --short | head        # 55 new, 30 changed files
    !git add -A && git commit -m "Flipbook studio, Antigravity skill, path fixes"

Then push the branch when you're ready: `git push -u origin flipbook-studio`.

## Don't

- Don't unzip this over an existing clone that has your own edits.
  Unzip it to a new folder and copy across what you need.
- Don't commit rendered videos or PNGs. Keep renders outside the repo.

## Quick check

    !apt-get -qq install -y libcairo2-dev ffmpeg > /dev/null
    !pip -q install pycairo numpy pillow
    %cd pipeline/flipbook_rig/studio
    !python3 scene.py scenes/horsemen_duel.json /content/test_out --stills 30,120 --preview-only
