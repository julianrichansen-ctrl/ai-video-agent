# Video production

For requests to assemble existing clips, run python agent.py check and use python agent.py render with absolute input paths in the user's order. Default to cut and keep the original framing. Use a fresh file in output/. For other aspect ratios, use the upstream workflow.

For AI productions, work from vendor/OpenMontage. Read AGENT_GUIDE.md there and use its production workflow and .venv Python. Keep project assets and checkpoints in projects/<project-id>/ within that checkout. If dependencies are missing, explain the setup command. Never print secrets or commit private assets. Use local providers by default and obtain approval before paid calls, uploading private footage, or publishing.

For educational reels, default to one 9:16 video at 1080x1920, 30 fps. Start with a concrete question, use a simple example, verify factual claims, and end with a useful takeaway. Align short caption changes with audible beats when music is requested. Use original or licensed material.

Verify the final file with ffprobe, review representative frames and check audio before reporting success. Copy the approved export into the root output/ directory without replacing prior work.
