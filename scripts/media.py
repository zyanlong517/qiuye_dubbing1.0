"""Read-only local video inspection and contact sheets, using Python 3.9+ and FFmpeg."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def ffmpeg():
    binary = os.environ.get('FFMPEG_BINARY') or shutil.which('ffmpeg')
    if binary:
        return binary
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    except Exception as exc:
        raise ValueError("没找到 FFmpeg。请启用工作台的 FFmpeg，或在当前 Python 环境安装 imageio-ffmpeg。") from exc


def call(args, inspect=False):
    cmd = [ffmpeg(), '-nostdin', '-hide_banner', '-loglevel', 'info' if inspect else 'error',
           '-n', '-protocol_whitelist', 'file,pipe', *map(str, args)]
    p = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    trace = p.stderr.decode('utf-8', 'replace')
    if inspect:
        return trace
    if p.returncode:
        raise ValueError('媒体读取或转换失败，请检查文件、格式及空间。' + trace[-600:])
    return p.stdout


def metadata(video):
    if not video.is_file():
        raise ValueError('请提供本地原片文件。')
    log = call(['-i', video.resolve()], inspect=True)
    duration = re.search(r'Duration: (\d+):(\d+):([0-9.]+)', log)
    stream = next((s for s in log.splitlines() if 'Stream #' in s and 'Video:' in s and 'attached pic' not in s), '')
    if not duration or not stream:
        raise ValueError('无法读取有效视频流或时长，请先导出常规 MP4 再试。')
    h, m, s = map(float, duration.groups())
    rate = re.search(r'([0-9.]+) fps', stream)
    return dict(duration=h*3600+m*60+s, fps=float(rate[1]) if rate else None,
                has_audio=bool(re.search(r'Stream #.*?Audio:', log)))


def sheets(video, out, start, end, fps, sound):
    from PIL import Image, ImageDraw, ImageFont
    meta = metadata(video)
    end = meta['duration'] if end is None else end
    if not 0 <= start < end <= meta['duration'] + .001 or not 0 < fps <= 120:
        raise ValueError('采样时间或帧率超出范围。')
    if (end-start)*fps > 1500.00001:
        raise ValueError('本次超过 1500 张采样，请按区间分批或降低预览帧率。')
    out.mkdir(parents=True, exist_ok=False)
    meta.update(start=start, end=end, sample_fps=fps, pages=[])
    with tempfile.TemporaryDirectory() as td:
        call(['-ss', start, '-i', video.resolve(), '-t', end-start, '-map', '0:V:0', '-an',
              '-vf', 'fps=%s:round=up,scale=300:270:force_original_aspect_ratio=decrease' % fps,
              '-q:v', 3, '-start_number', 0, Path(td) / '%06d.jpg'])
        frames = sorted(Path(td).glob('*.jpg'))
        if not frames:
            raise ValueError('没有提取到画面，请增大区间。')
        try:
            font = ImageFont.truetype('DejaVuSans.ttf', 16)
        except OSError:
            font = ImageFont.load_default()
        with Image.open(frames[0]) as first:
            w,h = first.size
        cols = max(3, min(6, 1120//w))
        size = cols*4
        for i in range(0, len(frames), size):
            paths = frames[i:i+size]
            canvas = Image.new('RGB', ((w+4)*cols, (h+28)*math.ceil(len(paths)/cols)), '#132435')
            draw = ImageDraw.Draw(canvas)
            times = []
            for j, f in enumerate(paths):
                x,y = (j%cols)*(w+4), (j//cols)*(h+28)
                t = round(start+(i+j)/fps, 5)
                with Image.open(f) as im:
                    canvas.paste(im,(x,y))
                draw.text((x+3,y+h+4), '%.3f s' % t, font=font, fill='#86f6e3')
                times.append(t)
            name='sheet_%03d.jpg' % (1+i//size)
            canvas.save(out/name, quality=92)
            meta['pages'].append({'file':name, 'seconds':times})
    if sound and meta['has_audio']:
        call(['-ss', start, '-i', video.resolve(), '-t', end-start, '-map', '0:a:0', '-vn',
              '-map_metadata', '-1', '-ac', 2, '-ar', 44100, '-c:a', 'pcm_s16le', out/'listen.wav'])
    (out/'review.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in meta.items() if k!='pages'}), len(meta['pages']), '张联系表',out)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description="按原片秒数制作看片联系表。首轮建议每秒 1–3 帧，重点动作另外放大。")
    cli.add_argument('video', type=Path)
    cli.add_argument('--out', type=Path, required=True)
    cli.add_argument('--start', type=float, default=0)
    cli.add_argument('--end', type=float)
    cli.add_argument('--fps', type=float, default=2)
    cli.add_argument('--listen', action='store_true')
    a = cli.parse_args()
    try:
        sheets(a.video, a.out, a.start, a.end, a.fps, a.listen)
    except ImportError:
        cli.error('抽帧联系表需要 Pillow。也可用工作台原生能力看原片。')
    except (OSError, ValueError) as e:
        cli.error(str(e))
