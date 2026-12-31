"""秋拾音效助手skill V1.0 · 只读检索本地秋拾短片音效库，Python 3.9+。"""
import argparse
from functools import lru_cache
import json
import hashlib
import tempfile
import os
from pathlib import Path
import re
import stat
import unicodedata

AUDIO = {".wav", ".wave", ".mp3", ".m4a", ".aac", ".flac", ".aif", ".aiff",
         ".aifc", ".ogg", ".oga", ".opus", ".wma", ".caf", ".mka", ".ac3"}
PACKAGES = (".fcpbundle", ".fcplibrary", ".imovielibrary", ".photoslibrary",
            ".logicx", ".band", ".app", ".bundle", ".pkg", ".prproj", ".drp")
LAYOUT = json.loads((Path(__file__).resolve().parents[1]/'references'/'library-layout.json').read_text(encoding='utf-8'))
NAME, LIB_ID, ALBUMS = LAYOUT['name'], LAYOUT['library_id'], LAYOUT['folders']
ALIASES = (NAME, LAYOUT['legacy_name'])
MARKER = 'qiushi-library.json'
INSTALL = Path("音乐音效素材安装包") / "音效包" / "秋拾实用音效库" / NAME
TYPES = ("音效", "环境音", "氛围音", "低频", "短配乐")
def excluded(name):
    return (name.startswith(".") or name.casefold().endswith(PACKAGES)
            or name in {"__MACOSX", "$RECYCLE.BIN", "System Volume Information"})


def visible(info):
    # Windows 隐藏文件、重解析点（包括目录联接），以及 macOS 隐藏标志。
    return not (stat.S_ISLNK(info.st_mode)
                or getattr(info, "st_file_attributes", 0) & 0x402
                or getattr(info, "st_flags", 0) & getattr(stat, "UF_HIDDEN", 0))


def directory(path):
    try:
        info = path.lstat()
        return stat.S_ISDIR(info.st_mode) and visible(info) and not excluded(path.name)
    except OSError:
        return False


def entries(path, directories_only=False):
    """只读遍历，不跟随链接。自动探测时跳过无访问权限的目录。"""
    try:
        with os.scandir(path) as items:
            for item in items:
                if excluded(item.name):
                    continue
                try:
                    if directories_only and not item.is_dir(follow_symlinks=False):
                        continue
                    info = item.stat(follow_symlinks=False)
                    if visible(info) and (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
                        yield Path(item.path), stat.S_ISDIR(info.st_mode)
                except FileNotFoundError:
                    continue
    except OSError:
        if not directories_only:
            raise



def absolute(path):
    return Path(os.path.abspath(Path(path).expanduser()))


def config_path():
    return Path.home()/'.qiushi-sound-design'/'last-library.json'


def read_json(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or not visible(info) or info.st_size > 32768:
        raise ValueError("识别文件不可读或不安全。")
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data,dict):
        raise ValueError("需要有效的音效库信息。")
    return data


def recall():
    path = config_path()
    try:
        if path.parent.is_symlink():
            return None
        data = read_json(path)
        if data['library_id']==LIB_ID and isinstance(data['root'],str):
            saved = Path(data['root'])
            if saved.is_absolute() and '\x00' not in str(saved):
                return saved
    except (OSError,ValueError,KeyError,RecursionError):
        pass
    return None


def remember(root):
    path=config_path()
    if path.parent.is_symlink() or path.is_symlink() or path.resolve().is_relative_to(root):
        raise ValueError('本地偏好位置不可用。')
    path.parent.mkdir(mode=0o700,exist_ok=True)
    record={'library_id':LIB_ID,'root':str(root)}
    with tempfile.TemporaryDirectory(dir=path.parent) as d:
        stage=Path(d)/'path.json'
        stage.write_text(json.dumps(record,ensure_ascii=False),encoding='utf-8')
        stage.chmod(0o600)
        stage.replace(path)


def check_root(root):
    if not root.is_absolute() or not directory(root):
        raise ValueError('请选择已解压、可读取的秋拾短片音效库。')
    marker=root/MARKER
    if marker.is_symlink():
        raise ValueError('音效库识别文件不能是链接。')
    if marker.exists():
        try:
            m=read_json(marker)
            if (m.get('schema')!=1 or m.get('library_id')!=LIB_ID or m.get('folders')!=ALBUMS
                    or not isinstance(m.get('version'),str)
                    or not re.fullmatch(r'[A-Za-z0-9._-]{1,32}',m['version'])
                    or type(m.get('audio_count')) is not int or m['audio_count']<1
                    or not re.fullmatch('[a-f0-9]{64}',str(m.get('catalog_sha256','')))):
                raise ValueError
        except (ValueError,RecursionError) as exc:
            raise ValueError('识别文件不匹配或版本不兼容，请选择完整的秋拾短片音效库。') from exc
    elif root.name in ALIASES:
        m={'version':'无标记','library_id':LIB_ID}
    else:
        raise ValueError('识别文件缺失。旧库请保留原文件夹名或使用「秋拾短片音效库」。')
    missing=[folder for folder in ALBUMS if not directory(root/folder)]
    if missing:
        raise ValueError('库内分类不完整，请检查解压位置。缺少 '+missing[0])
    return m


def discover(near=None, root=None):
    saved=None if root else recall()
    if root:
        base=absolute(root)
        if not directory(base):
            raise ValueError('指定位置无法读取，请检查路径或连接外置硬盘。')
        if base.name in ALIASES or (base/MARKER).exists() or (base/MARKER).is_symlink():
            check_root(base)
            return base.resolve(strict=True)
        bases=[base]
    else:
        bases=[]
        if saved:
            bases.extend([saved,saved.parent])
        for path in ([absolute(near)] if near else [])+[Path.cwd(),Path(__file__).resolve().parents[1]]:
            if path.is_file():
                path=path.parent
            bases.extend((path,path.parent))
        bases.extend(Path.home()/d for d in ('Desktop','Documents','Downloads','桌面','文档','下载'))
    found={}
    invalid=[]
    visited=set()
    def consider(p):
        if p in visited or not directory(p):
            return
        visited.add(p)
        if p.name not in ALIASES and not (p/MARKER).is_file():
            return
        try:
            m=check_root(p)
            found[p.resolve(strict=True)]=m['version']
        except (ValueError,OSError) as err:
            invalid.append(f'{p}  {err}')
    # Only known package paths and immediate marker-bearing children. No drive-wide scan.
    for b in dict.fromkeys(bases):
        if not directory(b) or b.parent==b and not root:
            continue
        consider(b)
        tails=INSTALL.parent.parts
        for i in range(len(tails)+1):
            parent=b.joinpath(*tails[i:])
            if not directory(parent):
                continue
            for name in ALIASES:
                consider(parent/name)
            if parent!=Path.home() and parent.parent!=parent:
                for child,_ in entries(parent,True):
                    if (child/MARKER).is_file():
                        consider(child)
    if len(found)>1:
        choices='\n'.join(f'{p}  版本 {v}' for p,v in found.items())
        raise ValueError('发现多份秋拾短片音效库，请确认使用哪一份，再用 --root 指定。\n'+choices)
    if not found:
        if invalid:
            raise ValueError(invalid[0])
        if saved:
            raise ValueError('上次的音效库暂时不可用。请连接外置硬盘，或告诉我移动后的位置。')
        raise ValueError('请先解压秋拾短片音效库，告诉我本地文件夹位置或开放读取权限。无需上传音效库。')
    return next(iter(found))


def catalog(root):
    files=[]
    sizes={}
    for album in ALBUMS:
        pending=[root/album]
        count=len(files)
        while pending:
            for path,is_dir in entries(pending.pop()):
                if is_dir:
                    pending.append(path)
                elif path.suffix.lower() in AUDIO:
                    rel=path.relative_to(root).as_posix()
                    key=unicodedata.normalize('NFC',rel)
                    if key in sizes:
                        raise ValueError('音频相对路径重复，无法可靠定位。')
                    sizes[key]=path.stat().st_size
                    files.append(rel)
        if len(files)==count:
            raise ValueError('分类中没有可读音频，请检查解压是否完整。'+album)
    payload=json.dumps(sizes,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
    return sorted(files,key=lambda s:(s.casefold(),s)),hashlib.sha256(payload).hexdigest()


def make_index(root=None, near=None):
    root=discover(near,root)
    m=check_root(root)
    files,digest=catalog(root)
    if 'catalog_sha256' in m and (m['audio_count']!=len(files) or digest!=m['catalog_sha256']):
        raise ValueError('音效库目录与识别文件不一致，请确认版本和解压完整性。')
    return {'root':str(root),'files':files,'library_id':LIB_ID,'version':m['version'],'catalog_sha256':digest}


def check_index(index):
    root=Path(index['root'])
    m=check_root(root)
    if index.get('library_id',LIB_ID)!=LIB_ID or ('catalog_sha256' in m and
            (m['catalog_sha256']!=index.get('catalog_sha256') or m['version']!=index.get('version'))):
        raise ValueError('音效库已切换，请重建索引。')
    return root



def resolve(index, number):
    """按索引 ID 取用本地音频。拒绝绝对路径、越界、链接、隐藏项和工程包。"""
    if not isinstance(index, dict) or not isinstance(index.get("root"), str):
        raise ValueError("无效的音效索引。")
    files = index.get("files")
    if not isinstance(files, list) or type(number) is not int or not 1 <= number <= len(files):
        raise ValueError("音效 ID 无效或超出索引范围。")
    root = check_index(index)
    if root.resolve(strict=True) != root:
        raise ValueError("音效库位置已变化，请重建索引。")
    rel = files[number - 1]
    if (not isinstance(rel, str) or "\\" in rel or "\x00" in rel or ":" in rel
            or rel.split('/')[0] not in ALBUMS or any(not part or excluded(part) for part in rel.split("/"))
            or Path(rel).suffix.lower() not in AUDIO):
        raise ValueError("索引中的音频路径无效。")
    path = root
    for part in rel.split("/"):
        path = path / part
        info = path.lstat()
        if not visible(info):
            raise ValueError("音频路径包含链接或隐藏项。")
    if not stat.S_ISREG(info.st_mode) or not path.resolve(strict=True).is_relative_to(root):
        raise ValueError("无法取用库内音频。")
    return path


MUSIC = re.compile(r'音乐|配乐|曲目|乐段|钢琴|古琴|古筝|吉他|小提琴|旋律|弦乐|鼓点|琴弦|大提琴|弦音|木鱼|乐器|击鼓|低音鼓|鼓声|piano|guitar|music|bgm',re.I)
VOICE = re.compile(r'人声|女声|男声|人群|呼吸|喘|说话|说笑|交谈|低语|私语|欢呼|呐喊|尖叫|喊声|笑声|哭声|对话|台词|旁白|whisper|voice|crowd|talk',re.I)


def norm(s):
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKC', s).casefold())


@lru_cache(maxsize=32000)
def features(rel):
    parts = rel.split('/')
    album, folder = parts[0].split('-')[0], parts[1].split('-')[0] if len(parts)>2 else ''
    label = Path(parts[-1]).stem
    if (album=='11' or (album=='7' and folder=='17')
            or re.search(r'配乐|背景音乐|纯音乐|音乐片段|钢琴曲|bgm|soundtrack|\bmusic\b', label, re.I)):
        kind = '短配乐'
    elif re.search(r'低频|低音|重低|超低|subbass|\b(?:sub|bass)\b',label,re.I):
        kind = '低频'
    elif (album=='3' and folder=='14') or re.search(r'氛围音|氛围底|情绪铺底|drone',label,re.I):
        kind = '氛围音'
    elif (album=='9' and folder not in ('10','11','12')) or re.search('环境声|环境音|环境氛围|场景底音',label):
        kind = '环境音'
    else:
        kind = '音效'
    sub = '/'.join(parts[1:-1])
    return kind, norm(label), norm(re.split('[（(]', sub)[0]), norm(sub), album


def permits_cue(rel):
    """排除整曲与循环铺底，只在第 11 类保留可供模型复核的短句。"""
    return (rel.split('/')[0]==ALBUMS[10] and '/01-短句（15秒内）/' in rel and
            not re.search(r'背景音乐|背景配乐|整首|完整版|循环|loop|bgm|full mix',Path(rel).stem,re.I))


def search(index, queries, kind=None, music=True, album=None, exclude=(), voice=True, no_bgm=False):
    """一次检索中，词组之间取并集，词组内部以空格分隔取交集。"""
    terms = [[norm(t) for t in q.split() if norm(t)] for q in queries]
    terms = [a for a in terms if a]
    omit = [norm(t) for t in exclude if norm(t)]
    if not terms or kind and kind not in TYPES:
        raise ValueError('请检查查询词和素材类型。')
    hits = []
    for n, rel in enumerate(index['files'], 1):
        typ, name, group, sub, folder = features(rel)
        if no_bgm and (typ=='短配乐' or MUSIC.search(name)) and not permits_cue(rel):
            continue
        if ((kind and typ!=kind) or (album and folder!=str(album))
                or (not voice and VOICE.search(name))
                or (not music and (typ=='短配乐' or MUSIC.search(name)))):
            continue
        if any(t in name or t in group for t in omit):
            continue
        best = 0
        for words in terms:
            scores = [120 if t==name else 85 if t in name else 32 if t in group
                      else 9 if t in sub else 0 for t in words]
            if min(scores):
                best = max(best, sum(scores)/len(words)+(len(words)-1)*2)
        if best:
            hits.append((best, len(name), n, typ, rel))
    hits.sort(key=lambda h: (-h[0], h[1], h[2]))
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    ix = sub.add_parser('index')
    for action in (ix,sub.add_parser('detect')):
        action.add_argument('--root',type=Path)
        action.add_argument('--near',type=Path)
    sub.add_parser('forget',help='只清除本机保存的位置')
    ix.add_argument('--remember',action='store_true',help='成功后在本机记住目录')
    ix.add_argument('--out', type=Path, required=True)
    q = sub.add_parser('search')
    q.add_argument('index', type=Path)
    q.add_argument('queries', nargs='+')
    q.add_argument('--exclude', nargs='+', default=[])
    q.add_argument('--album', type=int, choices=range(1,12))
    q.add_argument('--type', choices=TYPES)
    q.add_argument('--no-voice', action='store_true')
    q.add_argument('--no-bgm',action='store_true',help='排除背景音乐，保留第 11 类情绪短句候选')
    q.add_argument('--no-music', action='store_true')
    q.add_argument('--limit', type=int, default=12)
    a = parser.parse_args()
    try:
        if a.action=='forget':
            p=config_path()
            if recall() is not None:
                p.unlink()
            print('已清除本机记忆，原件未更改。')
        elif a.action=='detect':
            p=discover(a.near,a.root)
            print('找到',NAME,check_root(p)['version'],p)
        elif a.action=='index':
            data=make_index(a.root,a.near)
            if a.out.resolve().is_relative_to(Path(data['root'])):
                raise ValueError('请把索引存到库外的临时目录。')
            a.out.parent.mkdir(parents=True,exist_ok=True)
            with a.out.open('x',encoding='utf-8') as f:
                json.dump(data,f,ensure_ascii=False)
            if a.remember:
                try:
                    remember(Path(data['root']))
                except (OSError,ValueError):
                    print('无法保存本地路径，本次索引仍然可用。')
            print(NAME, data['version'], len(data['files']), '条')
        else:
            data=json.loads(a.index.read_text(encoding='utf-8-sig'))
            check_index(data)
            hits=search(data,a.queries,a.type,not a.no_music,a.album,a.exclude,not a.no_voice,a.no_bgm)
            for score,_,n,typ,rel in hits[:max(1,a.limit)]:
                print(n,typ,'目录线索' if score<45 else '名称匹配',rel,sep='\t')
            if not hits:
                print('没有匹配。请换同义词、动作声源或英文词。')
    except (ValueError,OSError,KeyError) as e:
        parser.error(str(e))


if __name__=='__main__':
    main()
