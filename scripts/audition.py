"""Decode cue candidates without changing source files."""
import argparse
import json
from pathlib import Path
import wave
import library
from media import call


def extract(index, number, offset, seconds, target):
    if not (0 <= offset < 86400 and 0 < seconds <= 600):
        raise ValueError('请核对音效截取范围，每段取用时长不超过 600 秒。')
    source = library.resolve(index, number)
    call(['-ss', offset, '-i', source, '-map', '0:a:0', '-vn', '-t', seconds,
          '-map_metadata', '-1', '-c:a', 'pcm_s16le', '-ar', 48000, '-ac', 2, target])
    with wave.open(str(target), 'rb') as wav:
        length = wav.getnframes()/wav.getframerate()
    if length < .01:
        raise ValueError(f'{source.name} 在指定位置无可用声音片段。')
    return round(length, 5)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description="按索引编号提取本地候选试听，输出至新建文件夹。")
    cli.add_argument('index', type=Path)
    cli.add_argument('ids', nargs='+', type=int)
    cli.add_argument('--offset', type=float, default=0)
    cli.add_argument('--seconds', type=float, default=6)
    cli.add_argument('--out', type=Path, required=True)
    args = cli.parse_args()
    try:
        data = json.loads(args.index.read_text(encoding='utf-8-sig'))
        if args.out.resolve().is_relative_to(Path(data['root']).resolve()):
            raise ValueError('请使用音效库之外的新试听目录。')
        args.out.mkdir(exist_ok=False, parents=True)
        for n in dict.fromkeys(args.ids):
            length = extract(data, n, args.offset, args.seconds, args.out/f'{n}.wav')
            print(n, length, library.resolve(data, n).name)
    except (ValueError, OSError, KeyError, wave.Error) as e:
        cli.error(str(e))
