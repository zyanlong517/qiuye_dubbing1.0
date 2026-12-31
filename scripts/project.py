"""Build one self-contained, project-only audition page from checked local picks."""
import argparse
from array import array
import base64
import hashlib
import json
from pathlib import Path
import re
import secrets
import subprocess
import sys
import unicodedata
import zlib

import library
from media import call, ffmpeg

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
RATE = 24000
MARKER = '<script type="application/json" id="project">'
SCHEMA = 'qiushi.project.1'


def b64(buf):
    return base64.b64encode(buf).decode('ascii')


def text(s, limit=80):
    if not isinstance(s,str) or not s.strip() or len(s)>limit or re.search(r'[\x00-\x1f]|[/\\]|://',s):
        raise ValueError(f'请使用简短、无路径的文字（最长 {limit} 字）。')
    return unicodedata.normalize('NFC',s.strip())


def tags(obj):
    values=obj.get('tags',[])
    if not isinstance(values,list):
        raise ValueError('tags 必须是数组。')
    return [text(word,32) for word in values]


def nfc(rel):
    return unicodedata.normalize('NFC',rel)


def checksum(path):
    crc=0
    with path.open('rb') as f:
        for buf in iter(lambda:f.read(1024*1024), b''):
            crc=zlib.crc32(buf,crc)
    return crc


def sample(path):
    # Decode at most 42 s. Large files are never loaded in full into memory.
    args=['-i',path]
    pcm=call([*args,'-map','0:a:0','-vn','-t',42,'-ac',1,'-ar',RATE,'-f','s16le','pipe:1'])
    samples=array('h',pcm)
    if sys.byteorder!='little':
        samples.byteswap()
    peak=max(abs(max(samples,default=0)),abs(min(samples,default=0)))
    if peak<4 or len(samples)<RATE//100:
        raise ValueError(f'{path.name} 起始片段无可试听信号，请核实或换选。')
    duration=len(samples)/RATE
    if duration>=41.99:
        log=call(args,inspect=True)
        timestamp=re.search(r'Duration: (\d+):(\d+):([\d.]+)',log)
        if not timestamp:
            raise ValueError(f'{path.name} 无法确认原始时长。')
        h,m,s=map(float,timestamp.groups())
        duration=max(duration,h*3600+m*60+s)
    threshold=max(3,peak//80)
    start=max(0,next(i for i,v in enumerate(samples) if abs(v)>=threshold)-RATE//12)
    start=min(start,max(0,len(samples)-RATE*2))
    clip=pcm[2*start:2*(start+RATE*12)]
    # MP3 is a preview only. Preserve source gain and leave the original intact.
    proc=subprocess.run([ffmpeg(),'-hide_banner','-loglevel','error','-f','s16le','-ar',str(RATE),
                         '-ac','1','-i','pipe:0','-map_metadata','-1','-c:a','libmp3lame',
                         '-b:a','80k','-write_xing','0','-f','mp3','pipe:1'],
                        input=clip, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode or not proc.stdout:
        raise ValueError('需要带 libmp3lame 的 FFmpeg 来生成试听。'+proc.stderr.decode('utf8','replace')[-250:])
    vals=samples[start:start+len(clip)//2]
    peaks=[max(map(abs,vals[i*len(vals)//144:(i+1)*len(vals)//144]),default=0) for i in range(144)]
    level=max(peaks)
    if not level:
        raise ValueError('所选预听区间为空。')
    bars=[round(15*(p/level)**.55) for p in peaks]
    wave=bytes((a<<4)+b for a,b in zip(bars[::2],bars[1::2]))
    signature=(round(duration,3),hashlib.sha256(pcm).digest())
    return signature,dict(duration=round(duration,3),offset=round(start/RATE,3),
                          seconds=round(len(clip)/(2*RATE),3),wave=b64(wave),preview=b64(proc.stdout))


def read_page(path):
    # No old code or media is executed or copied into a new page.
    raw=path.read_text(encoding='utf8')
    if raw.count(MARKER)!=1:
        raise ValueError('请使用此版生成的项目音效库。')
    data=json.loads(raw.split(MARKER,1)[1].split('</script>',1)[0])
    if data['schema']!=SCHEMA or not re.fullmatch('[a-f0-9]{24}',data['key']):
        raise ValueError('旧项目标识无效。')
    return data


def previous_groups(old,index):
    numbers={nfc(p):i for i,p in enumerate(index['files'],1)}
    groups={}
    for x in old['items']:
        rel=nfc(x['path'])
        if rel not in numbers:
            raise ValueError(f'原项目中的 {rel} 在当前索引中缺失，请检查音效库版本。')
        g=groups.setdefault((x['group'],x['scene']),dict(name=x['group'],scene=x['scene'],picks=[],featured=0))
        pick=dict(id=numbers[rel],file=Path(rel).name,tags=x['tags'],kind=x['kind'],_crc=x['crc'])
        if nfc(x['label'])!=nfc(Path(rel).stem):
            pick['label']=x['label']
        g['picks'].append(pick)
        g['featured']+=int(x['featured'])
    return list(groups.values())


def compile_plan(index,plan,old=None):
    title=text(plan.get('title',old and old['title']),48)
    music=plan.get('music',old['music'] if old else True)
    bgm=plan.get('background_music',old.get('background_music',True) if old else True)
    if type(bgm)!=bool:
        raise ValueError('background_music 请填 true 或 false。')
    voice=plan.get('voice',old.get('voice',True) if old else True)
    if type(voice)!=bool:
        raise ValueError('voice 请填 true 或 false。')
    if type(music)!=bool:
        raise ValueError('music 请填 true 或 false。')
    real=plan.get('real_only',old.get('real_only',False) if old else False)
    if type(real)!=bool:
        raise ValueError('real_only 请填 true 或 false。')
    if real:
        music=False
    blocked=plan.get('exclude',old.get('exclude',[]) if old else [])
    if not isinstance(blocked,list):
        raise ValueError('exclude 需要填写排除词列表。')
    blocked=list(dict.fromkeys(text(k,32) for k in blocked if library.norm(k)))
    groups=plan['groups']
    if not isinstance(groups,list) or (not groups and not old):
        raise ValueError('请先为本项目选音。')
    prior=previous_groups(old,index) if old else []
    seen,content,items=set(),set(),[]
    highlights={}
    for i,g in enumerate(prior+groups):
        name=text(g['name'],24)
        scene=text(g.get('scene',name),24)
        featured=g.get('featured',3)
        if type(featured)!=int or featured<0 or featured>5 or not isinstance(g['picks'],list):
            raise ValueError('每组 featured 为 0–5 的整数，picks 为数组。')
        count=0
        featured=min(featured,5-highlights.get(name,0))
        for pick in g['picks']:
            if not isinstance(pick,dict):
                raise ValueError('每条候选须包含 id 与 file。')
            n=pick['id']
            path=library.resolve(index,n)
            rel=nfc(index['files'][n-1])
            if nfc(pick['file'])!=nfc(path.name):
                raise ValueError(f'编号 {n} 对应的文件已变化，请重新检索。')
            typ=library.features(rel)[0]
            kind=pick.get('kind',typ)
            if kind not in library.TYPES:
                raise ValueError('未知类型 '+str(kind))
            if any(library.norm(k) in library.norm(path.stem) for k in blocked):
                print('按指定排除词跳过',path.name,file=sys.stderr)
                continue
            if real and (typ not in ('音效','环境音') or kind not in ('音效','环境音')
                         or pick.get('role','实' if i<len(prior) else '') not in ('实','环')):
                print('仅保留已确认的动作或环境声，已跳过',path.name,file=sys.stderr)
                continue
            if not voice and library.VOICE.search(path.stem):
                print('按无人声要求排除',path.name,file=sys.stderr)
                continue
            if not music and ('短配乐' in (typ,kind) or library.MUSIC.search(path.stem)):
                print('按无配乐要求排除',path.name,file=sys.stderr)
                continue
            cue=False
            if music and not bgm and ('短配乐' in (typ,kind) or library.MUSIC.search(path.stem)):
                if not library.permits_cue(rel):
                    print('按无背景音乐要求排除',path.name,file=sys.stderr)
                    continue
                kind='短配乐'
                cue=True
            if rel in seen:
                continue
            stat=path.stat()
            crc=checksum(path)
            if i<len(prior) and pick['_crc']!=crc:
                raise ValueError('补充项目时发现原文件不同，请重新关联原版音效库。')
            sig,preview=sample(path)
            if cue and preview['duration']>15.1:
                print('排除超过 15 秒的音乐段落',path.name,file=sys.stderr)
                continue
            if sig in content:
                print('已合并相同音频',path.name,file=sys.stderr)
                continue
            if stat.st_mtime_ns!=path.stat().st_mtime_ns:
                raise ValueError('文件生成期间发生变化，请重新核验。')
            seen.add(rel)
            content.add(sig)
            uid=hashlib.sha256(rel.encode()).hexdigest()[:20]
            caption=text(pick['label'],100) if 'label' in pick else path.stem
            items.append(dict(id=uid, path=rel, size=stat.st_size, crc=crc, label=caption, group='情绪短配乐（备选）' if cue else name,
                              scene=scene, kind=kind, featured=count<featured,
                              tags=list(dict.fromkeys(tags(pick)+tags(g))), **preview))
            count+=1
        highlights[name]=highlights.get(name,0)+min(count,featured)
        if not count:
            print('该组没有新增可用素材',name,file=sys.stderr)
    if not items:
        raise ValueError('没有符合要求的可用音效，无法生成空页面。')
    if music and not bgm:
        items.sort(key=lambda x:x['kind']=='短配乐')
        cues=[x for x in items if x['kind']=='短配乐']
        for j,x in enumerate(cues):
            x['featured']=j<3
    return dict(schema=SCHEMA,key=old['key'] if old else secrets.token_hex(12),title=title,
                music=music,background_music=bgm,voice=voice,real_only=real,exclude=blocked,items=items,
                library={'id':library.LIB_ID,'version':index.get('version','无标记'),
                         'catalog':index.get('catalog_sha256','')})


def render(data):
    markup=(ASSETS/'project.html').read_text(encoding='utf-8')
    encoded=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return (markup.replace('@@ART@@',b64((ASSETS/'hero.jpg').read_bytes()))
            .replace('@@APP@@',(ASSETS/'player.js').read_text(encoding='utf8'))
            .replace('@@PROJECT@@',encoded))


def verify(page):
    data=read_page(page)
    ids=set()
    for x in data['items']:
        if x['id'] in ids or x['seconds']<=0 or x['seconds']>12 or x['duration']<=0:
            raise ValueError('重复项或无效时长。')
        ids.add(x['id'])
        if len(base64.b64decode(x['wave'],validate=True))!=72 or len(base64.b64decode(x['preview'],validate=True))<100:
            raise ValueError('试听片段或波形损坏。')
        if x['kind']=='短配乐' and data.get('background_music') is False:
            if x['group']!='情绪短配乐（备选）' or not library.permits_cue(x['path']) or x['duration']>15.1:
                raise ValueError('短配乐备选不符合项目限制。')
        if not data['music'] and x['kind']=='短配乐':
            raise ValueError('含有不应出现的配乐。')
    if not ids or page.read_text(encoding='utf-8')!=render(data):
        raise ValueError('页面模板或数据不完整。')
    print(data['title'],len(set(x['group'] for x in data['items'])),'组',len(ids),'条',
          sum(x['featured'] for x in data['items']),'条精选',page)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('index',type=Path,nargs='?')
    p.add_argument('plan',type=Path,nargs='?')
    p.add_argument('--out',type=Path)
    p.add_argument('--extend',type=Path)
    p.add_argument('--verify',type=Path)
    a=p.parse_args()
    try:
        if a.verify:
            verify(a.verify)
            return
        if not a.index or not a.plan or not a.out or a.out.suffix.lower()!='.html':
            p.error('需要 index.json、plan.json 与 --out 项目名_项目音效库.html。')
        index=json.loads(a.index.read_text(encoding='utf-8-sig'))
        plan=json.loads(a.plan.read_text(encoding='utf-8-sig'))
        library.check_index(index)
        target=a.out.resolve()
        if target.is_relative_to(Path(index['root']).resolve()) or a.out.is_symlink() or target.exists():
            raise ValueError('请选用音效库外未占用的 HTML 文件名。')
        data=compile_plan(index,plan,read_page(a.extend) if a.extend else None)
        html=render(data)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('x',encoding='utf8') as out:
            out.write(html)
        verify(target)
    except (ValueError,KeyError,TypeError,OSError,IndexError,AttributeError) as e:
        p.error(f'请检查项目选音数据及本地环境。{e}')


if __name__=='__main__':
    main()
