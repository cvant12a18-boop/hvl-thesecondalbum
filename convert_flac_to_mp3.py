import subprocess
from pathlib import Path
from imageio_ffmpeg import get_ffmpeg_exe

ffmpeg = get_ffmpeg_exe()
root = Path(__file__).resolve().parent
audio_dir = root / 'audio'
flac_files = sorted(audio_dir.glob('*.flac'))
if not flac_files:
    print('No FLAC files found in', audio_dir)
    raise SystemExit(1)

print('Using FFmpeg:', ffmpeg)
for flac_path in flac_files:
    mp3_path = flac_path.with_suffix('.mp3')
    if mp3_path.exists():
        print('Skipping existing:', mp3_path.name)
        continue
    print('Converting:', flac_path.name, '->', mp3_path.name)
    subprocess.run([
        ffmpeg,
        '-y',
        '-i', str(flac_path),
        '-codec:a', 'libmp3lame',
        '-b:a', '320k',
        str(mp3_path)
    ], check=True)
print('Done converting', len(flac_files), 'files.')
