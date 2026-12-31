"""Build the menu solely from files present on this card. Never interpolate filenames into shell commands."""
from pathlib import Path
from xml.etree import ElementTree as ET
import os,sys,json,hashlib,runpy,re
HOME=Path('/tmp/ark')
ROOT=Path('/run')
SYSTEMS=[('arcade','아케이드'),('pokemon','포켓몬'),('tekken','철권'),('nes','패미컴'),('gb','게임보이'),('gbc','게임보이 컬러'),('gba','게임보이 어드밴스'),('snes','슈퍼 패미컴'),('n64','닌텐도 64'),('gamegear','게임기어'),('psp','PSP'),('neogeo','네오지오'),('mastersystem','마스터 시스템'),('dos','도스')]
def record(node,pairs):
 for k,v in pairs:
  if v:ET.SubElement(node,k).text=str(v)
def write(tree,p):
 draft=p.with_suffix('.pending')
 ET.ElementTree(tree).write(str(draft),encoding='utf-8')
 os.replace(str(draft),str(p))
def folders(sd):
 return [sd/'games']+[sd/'roms'/k for k,_ in SYSTEMS if k not in ('pokemon','tekken')]
def guidance(home,temporary):
 info=['게임이 없는 기본판입니다','H7DATA → games 폴더에 복사','아케이드 ZIP은 roms/arcade','전송 안내는 BOOT → H7WIFI.HTM','추가한 다음 기기를 다시 켜세요']
 if temporary:info=['저장소를 사용할 수 없습니다','전원을 끄고 SD카드를 확인하세요','BOOT의 SAFE.ON 설정을 확인하세요']
 album=ET.Element('gameList');systems=ET.Element('systemList')
 folder=home/'guide';folder.mkdir(exist_ok=True)
 for i,title in enumerate(info,1):
  ref='%02d.h7'%i;(folder/ref).touch()
  record(ET.SubElement(album,'game'),[('name',title),('path','./'+ref),('desc','H7   /   1.2.15     ·     사용 안내'),('image',str(ROOT/'guide.png'))])
 write(album,folder/'gamelist.xml')
 record(ET.SubElement(systems,'system'),[('name','guide'),('fullname','SD카드 확인' if temporary else '게임 추가 안내'),('path',folder),('extension','.h7'),('command','/usr/bin/python3 -I -B /run/cleanmenu.py info %ROM%'),('platform','ignore'),('theme','guide')])
 write(systems,home/'.emulationstation/es_systems.cfg')
def build(home,root):
 sd=home/'storage'
 temporary=not (sd/'h7data.id').is_file() or (home/'runtime/temporary10').exists()
 guidance(home,temporary)
 if temporary:return 0
 lib=home/'menu4';lib.mkdir(exist_ok=True)
 cat=runpy.run_path(str(root/'catalog.py'))
 cat['detect'].__globals__.update(store=sd,base=home,root=root)
 art=runpy.run_path(str(root/'art11.py'))
 cards=art['Cards'](sd,root)
 doc=ET.Element('systemList');routes={};albums={};seen=set()
 def add(key,groups,name,sysid,source):
  if not name or not name.strip() or key in routes:return
  item=ET.Element('game')
  record(item,[('path','./'+key+'.h7'),('name',name),('desc',dict(SYSTEMS).get(sysid,sysid.upper()))])
  file=Path(source)
  for ext in ('.png','.jpg','.jpeg'):
   sibling=file.with_suffix(ext)
   if sibling.is_file() and not sibling.is_symlink() and art['usable'](sibling):
    ET.SubElement(item,'image').text=str(sibling);break
  cards.attach(item,name,sysid)
  routes[key]=[sysid,str(file)]
  for group in groups:
   dest=lib/group;dest.mkdir(exist_ok=True);(dest/(key+'.h7')).touch()
   albums.setdefault(group,ET.Element('gameList')).append(item)
 for d in folders(sd):
  if not d.is_dir() or d.is_symlink() or d.parent.is_symlink():continue
  for p in sorted(d.iterdir(),key=lambda f:f.name.casefold()):
   if len(routes)>=12000:break
   try:
    sysid=cat['detect'](p)
    if not sysid:continue
    label=cat['clean'](p.stem)
    if not label or (sysid,p.name.casefold()) in seen:continue
    groups=[sysid]
    if cat['pok'](label):groups.append('pokemon')
    if re.search(r'tekken|철권|鉄拳|tektagt',label,re.I):groups.append('tekken')
    add('u'+hashlib.sha256(str(p).encode()).hexdigest()[:20],groups,label,sysid,p)
    seen.add((sysid,p.name.casefold()))
   except (OSError,ValueError,UnicodeError,IndexError) as exc:print('Skipped item',type(exc).__name__)
 fans=sd/'pokemon'
 if fans.is_dir() and not fans.is_symlink():
  for p in sorted(fans.iterdir())[:128]:
   if not p.is_dir() or p.is_symlink():continue
   if not all((p/q).is_file() for q in ('Game.ini','Data/Scripts.rxdata')):continue
   add('f'+hashlib.sha256(str(p).encode()).hexdigest()[:20],['pokemon'],cat['clean'](p.name),'xp',p)
 if not routes:return 0
 for group,title in SYSTEMS:
  if group not in albums:continue
  dest=lib/group;write(albums[group],dest/'gamelist.xml')
  record(ET.SubElement(doc,'system'),[('name',group),('fullname',title),('path',dest),('extension','.h7'),('command','/usr/bin/python3 -I -B /run/catalog.py play %ROM%'),('platform','ignore' if group in ('pokemon','tekken') else group),('theme',group)])
 (home/'routes.json').write_text(json.dumps(routes,separators=(',',':')),encoding='utf8')
 write(doc,home/'.emulationstation/es_systems.cfg')
 return len(routes)
if __name__=='__main__':
 if sys.argv[1]=='scan':print('User library',build(HOME,ROOT))
 elif sys.argv[1]=='guide':guidance(HOME,True)
 elif sys.argv[1]!='info':sys.exit(64)
