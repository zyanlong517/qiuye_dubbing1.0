"""秋拾选音判断卡。只生成内部检索线索，不自动把搜索结果加入项目。"""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import re
import unicodedata
import library

DATA = Path(__file__).resolve().parents[1] / 'references' / 'cards.json'
DECK = json.loads(DATA.read_text(encoding='utf-8'))
CARDS = {c['id']: c for c in DECK['cards']}
ROLES = DECK['roles']
NEG = re.compile(r'(?:不要|别加|不用|不想要|不需要|拒绝|避免|排除|去掉|没有|不加|不带|无须)[^，。！,.;；、\n]*?(?=只要|只想|但|改用|想要|[，。！,.;；、\n]|$)')
MUSIC, VOICE = library.MUSIC, library.VOICE
OFF_TOPIC = re.compile(r'cartoon|卡通|搞笑|诙谐|游戏结束|玩具|碎石脚步|电焊|触电电流|鬼畜|小黄人|搞怪|滑稽|综艺|魔法|法术|音效包广告|击杀|甩刀|技能释放|挥刀|砍杀|飞剑|枪击|机关枪|爆炸|鬼叫|鬼怪|闹鬼|恶搞',re.I)
ALIASES = {'误事':'whoosh','物事':'whoosh','雾视':'whoosh','雾式':'whoosh','上声停止':'上升停止',
           '上身停止':'上升停止','骑士音效':'起势音效','希区柯克变焦':'希区柯克',
           '哗一下':'快速呼','一盏接一盏':'一盏盏','不能有音乐':'不要音乐','滑动变焦':'希区柯克',
           '咔哒声':'咔哒','一根接一根':'一根根','嗖一下':'快速呼','跑起来了':'跑起来',
           '手指轻触':'点击','配音效':'选音','升格镜头':'升格','前冲':'快推','一闪一闪':'连续闪动',
           '咯登':'咯噔','回过神':'醒悟','水里':'水中','晕染':'晕开','无背景音乐':'不要音乐'}


def scene_text(value):
    value=unicodedata.normalize('NFKC',value).lower()
    for old,new in ALIASES.items():
        value=value.replace(old,new)
    # Only a hint. User limits take priority over keyword matches.
    return library.norm(NEG.sub(' ',value))


def match(scene, top=4):
    words=scene_text(scene)
    ranked=[]
    for c in CARDS.values():
        scores=[]
        for clue in c['cues']:
            parts=[scene_text(p) for p in clue.split('+')]
            if all(t and t in words for t in parts):
                scores.append(sum(min(6,len(t)) for t in parts)+2*(len(parts)-1))
        if scores:
            ranked.append((max(scores)+min(3,len(scores)-1),c['id']))
    return [CARDS[key] for val,key in sorted(ranked,key=lambda p:(-p[0],p[1]))[:top]]


def allowed_routes(card,only='',no_music=False,real=False):
    for r in card['routes']:
        if only and r['role'] not in only:
            continue
        if no_music and r['role'] in '乐器':
            continue
        if real and r['role'] not in '实环':
            continue
        yield r


@lru_cache(maxsize=32768)
def info(rel):
    label=Path(rel).stem
    kind,stem,_,_,group=library.features(rel)
    return (kind,stem,group,bool(MUSIC.search(label)),bool(VOICE.search(label)),
            bool(OFF_TOPIC.search(label)),library.norm(re.sub(r'[（(]同名\d+[）)]','',label)))


def candidates(index,route,limit=3,no_music=False,no_voice=False,exclude=(),direct=False,no_bgm=False):
    """Round-robin by search idea. Directory-only matches are never promoted."""
    role=route['role']
    if no_music and role in '乐器':
        return []
    keys=[[library.norm(k) for k in q.split()] for q in route['queries']]
    pools=[[] for _ in keys]
    omit=list(filter(None,map(library.norm,exclude)))
    for number,rel in enumerate(index['files'],1):
        typ,stem,album,musical,voice,offtopic,plain=info(rel)
        if no_bgm and (role in '乐器' or musical or typ=='短配乐') and not library.permits_cue(rel):
            continue
        if (offtopic and not direct) or (voice and no_voice) or any(k in stem for k in omit):
            continue
        if (typ=='短配乐')!=(role=='乐') or (no_music and musical):
            continue
        if ((role in '实环氛' and musical) or (role in '强氛' and voice)
                or (role=='环' and ('转场' in stem or '击中' in stem))):
            continue
        for j,parts in enumerate(keys):
            if not all(part in stem for part in parts):
                continue
            match_quality=(0 if stem==''.join(parts) else 1 if plain==''.join(parts) else 2)
            album_fit=album in {'实':('1','2','9','10'),'环':('9',),'氛':('3',),
                               '器':('3',),'强':('3',),'乐':('11',)}.get(role,())
            pools[j].append(((match_quality,not album_fit,len(stem),number),plain,number,typ,rel))
    for pool in pools:
        pool.sort(reverse=True)
    hits=[]
    seen=set()
    while any(pools) and len(hits)<limit:
        for j,pool in enumerate(pools):
            while pool:
                _,name,number,typ,rel=pool.pop()
                if name not in seen:
                    hits.append((number,typ,route['queries'][j],rel))
                    seen.add(name)
                    break
            if len(hits)==limit:
                break
    return hits


def music_limits(text):
    deny=r'(?:不(?:要|需要|用|加|带|想要|想加)|无|去掉|拒绝|禁止|排除|别加|别放)\s*(?:加|放|使用|有)?\s*'
    strict=bool(re.search(deny+r'(?:任何|所有|一切)?(?:情绪)?(?:短配乐|音乐|配乐|乐器|旋律)|只(?:需要|要|想要|留|找)(?:纯)?(?:环境声|环境音|拟声|原声|真实动作|脚步声|低频)',text,re.I))
    no_bgm=bool(re.search(deny+r'(?:任何|持续的?|整首的?|整段的?|全程的?)?(?:背景音乐|背景配乐|BGM|铺底音乐|整首音乐|整首配乐)',text,re.I))
    return strict,no_bgm


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group()
    cli.add_argument('--find',action='append',nargs='+',metavar='词组',help='补查声源，首项是用途字，后跟一组或多组同义词')
    mode.add_argument('--list',action='store_true',help='列出题名供模型按片段选卡')
    mode.add_argument('--match',metavar='片段',help='按明确线索提示可能相关的卡，不能代替语境判断')
    mode.add_argument('--cards',nargs='+',choices=CARDS,help='读指定卡及例外')
    cli.add_argument('--index',type=Path,help='用本次索引逐项搜索')
    cli.add_argument('--top',type=int,default=4)
    cli.add_argument('--limit',type=int,default=3,help='每个方向最多显示几条')
    cli.add_argument('--only',default='',help='保留角色，可连写。'+str(ROLES))
    cli.add_argument('--route',nargs='+',help='限定到卡内指定方向名，可传多个')
    cli.add_argument('--real-only',action='store_true',help='只看拟声与环境')
    cli.add_argument('--no-bgm',action='store_true',help='只排除持续背景音乐，允许情绪短句备选')
    cli.add_argument('--no-music',action='store_true')
    cli.add_argument('--no-voice',action='store_true')
    cli.add_argument('--exclude',nargs='+',default=[])
    cli.add_argument('--sources',action='store_true',help='展开来源题名，仅内部复核')
    opt=cli.parse_args()
    if not any([opt.list,opt.cards,opt.match,opt.find]):
        cli.error('请提供判断卡、画面线索或声源。')
    if opt.find and (not opt.index or opt.list):
        cli.error('补查需要本次索引。')
    if opt.list:
        for c in CARDS.values():
            print(c['id'],c['title'])
        return
    if not 1<=opt.top<=len(CARDS) or opt.limit<1 or not set(opt.only)<=set(ROLES):
        cli.error('请检查数量或角色代码。')
    pick=match(opt.match,opt.top) if opt.match is not None else [CARDS[k] for k in dict.fromkeys(opt.cards or [])]
    if not pick and not opt.find:
        print('没有足够明确的线索。按具体声源自由检索，不强行套卡。')
        return
    if opt.match:
        strict,bg=music_limits(opt.match)
        opt.no_music |= strict
        opt.no_bgm |= bg
        if re.search('不(?:要|需要|用|加|带)(?:任何)?人声|无人声',opt.match):
            opt.no_voice=True
        if re.search('只(?:需要|要|找|想要|想找|用|留)(?:真实|写实|现场|动作)?(?:拟声|环境声|环境音|原声)',opt.match):
            opt.real_only=True
    if opt.route:
        unknown=set(opt.route)-{r['name'] for c in pick for r in c['routes']}
        if unknown:
            cli.error('检查方向名。'+', '.join(sorted(unknown)))
    try:
        index=None
        if opt.index:
            index=json.loads(opt.index.read_text(encoding='utf-8-sig'))
            library.check_index(index)
        seen=set()
        def emit(rows):
            for n,kind,key,rel in rows:
                if n not in seen:
                    library.resolve(index,n)
                    print('   ',n,kind,key,rel,sep='\t')
                    seen.add(n)
        for group in opt.find or []:
            if len(group)<2 or group[0] not in ROLES or any(not library.norm(t) for t in group[1:]):
                cli.error('补查格式为 --find 实 锅盖 盖子')
            route=dict(role=group[0],queries=group[1:])
            if not list(allowed_routes({'routes':[route]},opt.only,opt.no_music,opt.real_only)):
                continue
            print('片段声源',group[0],*group[1:])
            hits=candidates(index,route,opt.limit,opt.no_music,opt.no_voice,opt.exclude,direct=True,no_bgm=opt.no_bgm)
            emit(hits)
            if not hits:
                print('没有直接名称命中。')
        for c in pick:
            print('\n'+c['id'],c['title'],' · ',' '.join(c['refs']))
            print('判断',c['rule'])
            print('边界',c['avoid'])
            if opt.sources:
                for ref in c['refs']:
                    print('依据',ref,DECK['sources'][ref])
            routes=list(allowed_routes(c,opt.only,opt.no_music,opt.real_only))
            if opt.route:
                routes=[r for r in routes if r['name'] in opt.route]
            if not routes:
                print('限制条件下本卡无适用方向，跳过。')
            for r in routes:
                print('  ['+r['role']+']',r['name'],'·',' / '.join(r['queries']))
                if index is None:
                    continue
                hits=candidates(index,r,opt.limit,opt.no_music,opt.no_voice,opt.exclude,no_bgm=opt.no_bgm)
                emit(hits)
                if not hits:
                    print('    暂无符合条件的名称命中，跳过或按实际声源重查。')
    except (ValueError,KeyError,TypeError,OSError) as exc:
        cli.error('检查秋拾短片音效库索引。'+str(exc))


if __name__=='__main__':
    main()
