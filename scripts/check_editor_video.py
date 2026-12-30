"""Verify one private, silent EDIT-01 master and extract five review frames."""
import hashlib
import json
from pathlib import Path
from subprocess import check_output, run


def check(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    info = json.loads(check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)
    ]))
    streams = info['streams']
    if len(streams) != 1 or streams[0]['codec_type'] != 'video':
        raise ValueError('Expected one video stream with no audio or other tracks')
    video = streams[0]
    duration = float(info['format']['duration'])
    if not 5.9 <= duration <= 6.1 or video['width'] * 9 != video['height'] * 16:
        raise ValueError('Review the shot brief before accepting a different duration or aspect ratio')
    decoded = check_output([
        'ffmpeg', '-v', 'error', '-xerror', '-i', str(path), '-f', 'framemd5', '-'
    ]).splitlines()
    hashes = [line.split(b',')[-1] for line in decoded if not line.startswith(b'#')]
    if len(set(hashes)) < 5:
        raise ValueError('Insufficient distinct frames to review motion')
    indices = [round((len(hashes)-1)*i/4) for i in range(5)]
    for percent, index in zip(range(0, 101, 25), indices):
        run(['ffmpeg', '-v', 'error', '-y', '-i', str(path), '-vf',
             f'select=eq(n\\,{index})', '-frames:v', '1',
             str(path.with_name(f'review-{percent:03}.png'))], check=True)
    with path.open('rb') as source:
        digest = hashlib.file_digest(source, 'sha256').hexdigest()
    result = dict(sha256=digest, bytes=path.stat().st_size, seconds=duration,
                  frames=len(hashes), sample_frames=indices, audio=False,
                  visual_review='pending', **{k: video[k] for k in
                  ('width', 'height', 'codec_name', 'avg_frame_rate')})
    path.with_suffix('.json').write_text(json.dumps(result, indent=2))


if __name__ == '__main__':
    check(Path(__file__).resolve().parents[1] / 'review/1D/video/EDIT-01.mp4')
