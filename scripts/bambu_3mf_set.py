"""改 Bambu 3mf 的切片參數(另存新檔)，可選擇清除分色上色。
用法: python3 -I bambu_3mf_set.py in.3mf out.3mf '{"key":"value",...}' [--strip-paint]
- list 型參數給單值會自動複製成每個耗材一份
- 改過的 key 依類別加進 different_settings_to_system：[0] 切片、[1..n] 各耗材、[最後] 印表機
  （耗材 key 只寫進 [0] 的話，GUI 開檔會把耗材預設重新載入、改過的值被蓋回系統值。
   2026-12-08 實測：overhang_fan_speed 100 → GUI 切片變 50；首層溫度一再被蓋回大概也是同原因）
"""
import json,sys,zipfile,re
src,out=sys.argv[1],sys.argv[2]; ch=json.loads(sys.argv[3]); strip='--strip-paint' in sys.argv
zin=zipfile.ZipFile(src); p='Metadata/project_settings.config'; d=json.loads(zin.read(p))
for k,v in ch.items():
    if k not in d: print('WARN 未知參數:',k)
    if isinstance(d.get(k),list) and not isinstance(v,list): v=[v]*len(d[k])
    d[k]=v
def _keys(sub):
    import os,glob
    ks=set()
    for f in glob.glob(os.path.expanduser('~/Library/Application Support/BambuStudio/system/BBL/'+sub+'/**/*.json'),recursive=True):
        try: ks|=set(json.load(open(f)))
        except Exception: pass
    return ks-{'name','inherits','from','instantiation','setting_id','type','compatible_printers','description'}
FIL,MAC=_keys('filament'),_keys('machine')
dst=d.get('different_settings_to_system')
if dst:   # some saved projects do not carry this field
    nf=len(dst)-2
    def add(i,k):
        ds=set(filter(None,dst[i].split(';'))); ds.add(k); dst[i]=';'.join(sorted(ds))
    for k in ch:
        if k in FIL and nf>0:
            for i in range(1,1+nf): add(i,k)
            print('耗材設定:',k)
        elif k in MAC and k not in('curr_bed_type',): add(len(dst)-1,k); print('印表機設定:',k)
        else: add(0,k)
z=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
for i in zin.infolist():
    b=zin.read(i.filename)
    if i.filename==p: b=json.dumps(d,indent=4,ensure_ascii=False).encode()
    elif strip and i.filename.startswith('3D/Objects/'): b=re.sub(rb' paint_color="[^"]*"',b'',b)
    z.writestr(i,b)
z.close(); print('ok', out)
