"""按用户指定的顺序整理选音素材。只读本地文件，不执行文档中的公式、链接或宏。"""
import argparse
import json
from pathlib import Path
import posixpath
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile
from urllib.parse import unquote

IMAGES={'.jpg','.jpeg','.png','.webp','.heic','.tif','.tiff','.bmp','.gif','.avif'}
MOVIES={'.mov','.mp4','.mkv','.m4v','.avi','.webm','.mts','.mxf'}
TEXT={'.md','.txt','.csv','.tsv','.srt','.vtt','.ass'}


def attr(el,name):
    return next((v for k,v in el.attrib.items() if k.split('}')[-1]==name),'')


def joined(el):
    return ''.join(t.text or '' for t in el.findall('.//{*}t'))


class Office:
    def __init__(self,z,out):
        self.z,self.out,self.images=z,out,{}
        self.members=set(z.namelist())
        if len(self.members)>10000 or len(self.members)!=len(z.infolist()):
            raise ValueError('文档过大或包含重复条目，请使用工作台查看。')
        self.remaining=256*1024*1024

    def read(self,key):
        info=self.z.getinfo(key)
        self.remaining-=info.file_size
        if info.file_size>32*1024*1024 or self.remaining<0:
            raise ValueError('文档过大，请分段查看。')
        return self.z.read(key)

    def xml(self,key):
        raw=self.read(key)
        if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper() or b'\x00' in raw:
            raise ValueError('不支持此 XML 格式。')
        return ET.fromstring(raw)

    def relations(self,key):
        folder,name=posixpath.split(key)
        rel=posixpath.join(folder,'_rels',name+'.rels')
        if rel not in self.members:
            return {}
        result={}
        for e in self.xml(rel):
            target=unquote(e.get('Target',''))
            if e.get('TargetMode')=='External' or ':' in target or '\\' in target:
                continue
            member=posixpath.normpath(posixpath.join(folder,target)).lstrip('/')
            if member in self.members and member.startswith(('word/','xl/')):
                result[e.get('Id')]=member
        return result

    def pictures(self,el,rels):
        images=[]
        for img in el.findall('.//{*}blip'):
            key=rels.get(attr(img,'embed'),'')
            ext=Path(key).suffix.lower()
            if ext not in IMAGES or not key.startswith(('xl/media/','word/media/')):
                continue
            if key not in self.images:
                dest=self.out/('frame_%04d'% (len(self.images)+1)+ext)
                with dest.open('xb') as f:
                    f.write(self.read(key))
                self.images[key]=dest.name
            images.append(self.images[key])
        return images

    def workbook(self):
        key='xl/workbook.xml'
        rels=self.relations(key)
        shared='xl/sharedStrings.xml'
        strings=[joined(e) for e in self.xml(shared)] if shared in self.members else []
        sheets=[]
        for sheet in self.xml(key).findall('.//{*}sheet'):
            if sheet.get('state','visible')!='visible':
                continue
            part=rels.get(attr(sheet,'id'),'')
            if not part.startswith('xl/worksheets/'):
                continue
            doc=self.xml(part)
            rows={}
            def row(n):
                return rows.setdefault(n,dict(row=n,cells={},pictures=[]))
            for tr in doc.findall('.//{*}sheetData/{*}row'):
                n=int(tr.get('r',len(rows)+1))
                if tr.get('hidden') in ('1','true'):
                    continue
                for cell in tr.findall('{*}c'):
                    val=cell.findtext('{*}v','')
                    kind=cell.get('t','')
                    if kind=='s' and val.isdigit() and int(val)<len(strings):
                        val=strings[int(val)]
                    elif kind=='inlineStr':
                        val=joined(cell)
                    if val:
                        row(n)['cells'][cell.get('r',str(len(row(n)['cells'])+1))]=val
            links=self.relations(part)
            for drawing in doc.findall('{*}drawing'):
                draw=links.get(attr(drawing,'id'),'')
                if not draw.startswith('xl/drawings/'):
                    continue
                pics=self.relations(draw)
                for anchor in self.xml(draw):
                    start=anchor.find('{*}from')
                    if start is None:
                        continue
                    n=1+int(start.findtext('{*}row','0'))
                    for name in self.pictures(anchor,pics):
                        row(n)['pictures'].append({'column':1+int(start.findtext('{*}col','0')),'image':name})
            sheets.append(dict(sheet=sheet.get('name'),rows=[rows[n] for n in sorted(rows)]))
        return {'sheets':sheets,'embedded':len(self.images)}

    def word(self):
        key='word/document.xml'
        rels=self.relations(key)
        content=[]
        for para in self.xml(key).findall('.//{*}body//{*}p'):
            s=joined(para)
            pics=self.pictures(para,rels)
            if s or pics:
                content.append(dict(text=s,pictures=pics))
        return dict(paragraphs=content,embedded=len(self.images))


def load(source,out,i,span=None):
    if not source.is_file() or source.is_symlink():
        raise ValueError('请指定可读取的本地素材。')
    ext=source.suffix.lower()
    record=dict(order=i,source=source.name)
    if ext in IMAGES:
        record.update(kind='图片',inspect='看原图，核对图号和文字。')
    elif ext in MOVIES:
        record.update(kind='视频片段' if span else '完整视频',seconds=span,inspect='按委托范围看片和核听。')
    elif ext in TEXT:
        if source.stat().st_size>12*1024*1024:
            raise ValueError('请分段阅读长文本。')
        raw=source.read_bytes()
        record.update(kind='文字或字幕',text=raw.decode('utf-16' if raw[:2] in (b'\xff\xfe',b'\xfe\xff') else 'utf-8-sig'))
    elif ext in ('.xlsx','.docx'):
        folder=out/('input_%03d'%i)
        folder.mkdir()
        with ZipFile(source) as z:
            data=Office(z,folder)
            doc=data.workbook() if ext=='.xlsx' else data.word()
        record.update(kind='分镜表' if ext=='.xlsx' else '文稿',folder=folder.name,**doc)
    elif ext=='.pdf':
        record.update(kind='文档',inspect='查看原始页面，核对图文顺序。')
    else:
        raise ValueError('此格式请用工作台直接读取。')
    return record


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('sources',type=Path,nargs='*')
    cli.add_argument('--brief',default='')
    cli.add_argument('--range',type=float,nargs=2,metavar=('起秒','止秒'))
    cli.add_argument('--out',required=True,type=Path)
    args=cli.parse_args()
    if not args.sources and not args.brief.strip():
        cli.error('请提供画面、情节或素材。')
    if args.range and (not 0<=args.range[0]<args.range[1]<float('inf') or
                       sum(s.suffix.lower() in MOVIES for s in args.sources)!=1):
        cli.error('片段范围需对应一条视频，结束时间应晚于开始时间。')
    try:
        args.out.mkdir(parents=True,exist_ok=False)
        records=[load(s,args.out,i,args.range) for i,s in enumerate(args.sources,1)]
        result=dict(brief=args.brief,inputs=records)
        (args.out/'review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print('已整理',len(records),'份输入，按原顺序核对画面与文字。')
        for r in records:
            print(r['order'],r['kind'],r['source'],r.get('embedded',''))
    except (OSError,KeyError,IndexError,ValueError,RuntimeError,BadZipFile,ET.ParseError) as e:
        cli.error(str(e))


if __name__=='__main__':
    main()
