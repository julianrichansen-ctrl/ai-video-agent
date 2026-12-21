# AI Video Agent

Use OpenMontage with a coding assistant for production, or join existing clips locally with Python and FFmpeg. The local command fits the whole frame with padding, preserves audio, adds silence for silent clips and exports 1080 × 1920 H.264/AAC at 30 fps.

## Windows quick start

In GitHub Desktop, fetch the latest changes, select the integration branch (or main after merge), then use Repository → Open in Terminal. Install Git, Python 3.10+ and FFmpeg including ffprobe on PATH. Run from the repository root.

```powershell
py -3 agent.py setup
py -3 agent.py check
py -3 -m unittest -v
```

Setup checks out both pinned submodules. The test creates temporary sample clips. To use your own, create a media folder and put at least two clips in it.

```powershell
py -3 agent.py render media/intro.mp4 media/story.mp4 --transition crossfade -o output/first.mp4
```

Choose cut (default), fade or crossfade. Use clips longer than the 0.5 second transition. Use a new output filename each time. On macOS/Linux replace py -3 with python3.

## AI production

Install Node.js with npm (upstream recommends 22.23.4). For the full workflow run `py -3 agent.py setup --full`. This downloads Python and Node dependencies and creates vendor/OpenMontage/.env if missing. Configure only the providers you need using [the provider guide](vendor/OpenMontage/docs/PROVIDERS.md). Keep credentials local. This repository is public.

Open this folder with a coding assistant that reads AGENTS.md, such as Codex. Try asking it to “Plan one 20-second educational reel showing why the same grocery budget buys less. Use original graphics, beat-synced captions and local tools. Show me the script before rendering.”

The assistant runs the upstream workflow. Setup alone does not start an autonomous service. Local stitching needs no AI account or API key.

## Source and updates

- [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) supplies the production workflow and VideoStitch tool (AGPL-3.0).
- [Commonroom](https://github.com/OpenMontageInc/Commonroom) is an optional desktop workspace (Apache-2.0). Follow its own README to install it and open this repository as your workspace. The renderer does not launch it.

Both projects retain their own licenses and histories. After pulling updates, rerun setup to match the pinned revisions. Keep personal footage in media/, briefs in briefs/ and exports in output/. Check GitHub Desktop's changes before committing.
