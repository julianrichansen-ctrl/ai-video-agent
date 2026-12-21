"""Local OpenMontage bridge for an AI coding assistant."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "vendor" / "OpenMontage"


def run(*args, cwd=ROOT):
    subprocess.run(args, cwd=cwd, check=True)


def setup(full):
    run("git", "submodule", "update", "--init", "--recursive")
    if not full:
        return
    env = ENGINE / ".venv"
    run(sys.executable, "-m", "venv", env)
    python = env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    run(python, "-m", "pip", "install", "--upgrade", "pip>=26.2.2", cwd=ENGINE)
    run(python, "-m", "pip", "install", "-r", "requirements.txt", "piper-tts", cwd=ENGINE)
    run(shutil.which("npm") or "npm", "ci", cwd=ENGINE / "remotion-composer")
    if not (ENGINE / ".env").exists():
        shutil.copyfile(ENGINE / ".env.example", ENGINE / ".env")


def check():
    for command in ("ffmpeg", "ffprobe"):
        if not shutil.which(command):
            raise SystemExit(f"Install {command} and add it to PATH.")
    if not (ENGINE / "tools/video/video_stitch.py").is_file():
        raise SystemExit("Run python agent.py setup first.")
    sys.path.insert(0, str(ENGINE))
    from tools.video.video_stitch import VideoStitch
    return VideoStitch()


def render(args):
    tool = check()
    clips = [p.resolve(strict=True) for p in args.clips]
    out = args.output.absolute()
    if len(clips) < 2 or not all(p.is_file() for p in clips):
        raise SystemExit("Provide at least two input files.")
    if out.exists() or out.suffix.lower() != ".mp4":
        raise SystemExit("Choose a new .mp4 output path.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        # Normalize before joining so even matching landscape clips export vertically.
        parts = []
        for i, clip in enumerate(clips):
            part = str(Path(tmp) / f"{i}.mp4")
            audio = subprocess.check_output([
                "ffprobe", "-v", "error", "-select_streams", "a:0",
                "-show_entries", "stream=index", "-of", "csv=p=0", clip
            ]).strip()
            silence = [] if audio else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            run("ffmpeg", "-nostdin", "-v", "error", "-i", clip, *silence,
                "-map", "0:v:0", "-map", "0:a:0" if audio else "1:a:0",
                "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30",
                "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-af", "apad", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-shortest", part)
            parts.append(part)
        joined = Path(tmp) / "joined.mp4"
        result = tool.execute(dict(operation="stitch", clips=parts,
                                   output_path=str(joined), transition=args.transition))
        if not result.success:
            raise SystemExit(result.error or "OpenMontage stitch failed")
        run("ffmpeg", "-v", "error", "-nostdin", "-n", "-i", joined,
            "-c", "copy", "-movflags", "+faststart", out)
    print(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    install = commands.add_parser("setup", help="Fetch both projects")
    install.add_argument("--full", action="store_true", help="Install production dependencies")
    commands.add_parser("check", help="Check local stitching requirements")
    video = commands.add_parser("render", help="Combine clips into a vertical MP4")
    video.add_argument("clips", type=Path, nargs="+")
    video.add_argument("-o", "--output", type=Path, default=Path("output/reel.mp4"))
    video.add_argument("--transition", choices=["cut", "fade", "crossfade"], default="cut")
    args = parser.parse_args()
    if args.command == "setup":
        setup(args.full)
    elif args.command == "render":
        render(args)
        return
    check()
    print("OpenMontage local stitching is ready.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))
