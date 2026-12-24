# -*- coding: utf-8 -*-
"""Compute nominal per-route outputs for every datasource entry (2.9.2 RecEx).
Chain simulation (1 crushed ore in, nominal counts, NO chance fields in source):
 mode0: keep crushed (no processing)
 mode1: washer(water) -> macerate(purified) -> centrifuge(pure dust)
 mode2: macerate(crushed) -> centrifuge(impure dust)
 mode3: washer(water) -> sifter(purified)   [sifter outputs are chance-based slots]
 mode4: washer(water) -> thermal(purified) -> macerate(centrifuged) -> centrifuge(pure dust)
 mode5: chembath(mercury) -> thermal(purified) -> macerate(centrifuged) -> centrifuge(pure dust)
 mode6: chembath(persulfate) -> sifter(purified) [chance slots]
 mode7: washer(water) only
"""
import json, re, collections, os
SRC=os.path.expanduser("~/workspace/gtnh-recipe-web/recipes-gt.json")
DS=os.path.expanduser("~/workspace/mineral-dict-check/MineralDict/GTNH-MineralDict/Assets/datasource.json")
with open(SRC) as f: data=json.load(f)
machines={m["n"]:m for m in data["sources"][0]["machines"]}
def items(r,k): return [(it.get("lN") or "", it.get("a",1)) for it in r.get(k,[])]
def fluids(r): return [(fi.get("lN") or "", fi.get("a",0)) for fi in r.get("fI",[])]
IDX=collections.defaultdict(list); ALL=set()
for mn,m in machines.items():
    for r in m["recs"]:
        for n,a in items(r,"iI")+items(r,"iO"): ALL.add(n)
        for n,a in items(r,"iI"): IDX[(mn,n)].append(r)
def recs(mn,name): return IDX.get((mn,name),[])
CR=[re.compile(r"^粉碎的(.+?)矿石$"),re.compile(r"^粉碎(.+?)矿石$"),re.compile(r"^研磨(.+?)矿石$"),re.compile(r"^粉碎的(.+)$")]
PU=[re.compile(r"^洗净的(.+?)矿石$"),re.compile(r"^洗净的(.+)$")]
CE=[re.compile(r"^离心(.+?)矿石$")]
def ext(ps,n):
    for p in ps:
        m=p.match(n)
        if m: return m.group(1)
crushed={}; purified={}; centrifuged={}
for n in ALL:
    b=ext(CR,n)
    if b and "洗净" not in n:
        if b not in crushed or n.startswith("粉碎的"): crushed[b]=n
    b=ext(PU,n)
    if b: purified[b]=n
    b=ext(CE,n)
    if b: centrifuged[b]=n
BASES=sorted(set(crushed)|set(purified)|set(centrifuged))

def first_rec(mn,name,fluid=None):
    for r in recs(mn,name):
        if fluid is None: return r
        if any(fn==fluid for fn,fa in fluids(r)): return r
    return None
def outs(r): return collections.Counter({n:a for n,a in items(r,"iO")}) if r else collections.Counter()
def follow(cnt, form_name):
    """split counter into (kept form count, rest)"""
    return cnt

def simulate(base, mode):
    cn=crushed.get(base); pn=purified.get(base); tn=centrifuged.get(base)
    total=collections.Counter(); notes=[]
    def macerate(name):
        r=first_rec("研磨机",name)
        return outs(r)
    def centrifuge_dust(dustname):
        r=first_rec("离心机",dustname)
        return outs(r)
    def dust_step(counter, kind):
        # kind: 'pure' or 'impure' -- find dust entries in counter and centrifuge them
        res=collections.Counter()
        for n,a in counter.items():
            if ("洁净" in n or "纯净" in n or "含杂" in n):
                r=first_rec("离心机",n)
                if r:
                    for k,v in outs(r).items(): res[k]+=v*a
                else:
                    res[n]+=a; notes.append(f"离心配方未找到:{n}")
            else:
                res[n]+=a
        return res
    if mode==0 or cn is None:
        return {"outputs": {cn or f"粉碎{base}": 1}}
    if mode in (1,3,4,7):
        r=first_rec("洗矿机",cn,"水") or first_rec("洗矿机",cn)
        total+=outs(r)
    elif mode==5:
        r=first_rec("化学浸洗机",cn,"汞")
        total+=outs(r)
    elif mode==6:
        r=first_rec("化学浸洗机",cn,"过硫酸钠")
        total+=outs(r)
    elif mode==2:
        total+=macerate(cn)
        total=dust_step(total,'impure')
        return finish(total, base)
    # remove purified from total, process it
    if pn and total.get(pn):
        del total[pn]
        if mode==7:
            total[pn]=1
            return finish(total, base, main_override=pn)
        if mode in (3,6):
            r=first_rec("筛选机",pn)
            total+=outs(r)
            notes.append("筛选机产物为概率产出（槽位列出，期望以 NEI 百分比为准）")
            return finish(total, base, sifter=True)
        if mode==1:
            step=macerate(pn); total+=dust_step(step,'pure')
            return finish(total, base)
        if mode in (4,5):
            r=first_rec("热力离心机",pn)
            th=outs(r)
            if tn and th.get(tn):
                del th[tn]
                step=macerate(tn); th+=dust_step(step,'pure')
            total+=th
            return finish(total, base)
    return finish(total, base)

def finish(total, base, main_override=None, sifter=False):
    # main product = the dust/gem whose name contains base core or is largest non-stone
    return {"outputs": dict(total), "notes": []}

with open(DS) as f: ds=json.load(f)
MANUAL={"Xenotime":"磷钇","Lepersonnite":"莱普生石","RareEarthI":"稀土（I）","RareEarthII":"稀土（II）","RareEarthIII":"稀土（III）","BArTiMaEuSNeK":"BArTiMaEuSNeK","Tartarite":"熔火之石","TengamRaw":"生镃","SiliconSolarGrade":"太阳能级硅（多晶硅）"}
def find_base(en, zh):
    if en in MANUAL: return MANUAL[en]
    if zh in BASES: return zh
    cands=[b for b in BASES if b in zh or zh in b]
    if cands: return sorted(cands, key=len, reverse=True)[0]
    return None
result={}
missing=[]
for r in ds:
    en, zh, mode = r["Name"], r["NameZh"], r["Mode"]
    base=find_base(en, zh)
    if not base:
        missing.append((en,zh,mode)); continue
    sim=simulate(base, mode)
    result.setdefault(mode, []).append({"name":en,"zh":zh,"base":base,"outputs":sim["outputs"]})
print("missing matches:", missing)
with open(os.path.expanduser("~/workspace/mineral-dict-check/route-totals.json"),"w") as f:
    json.dump({"modes":result,"missing":missing}, f, ensure_ascii=False, indent=1)
for m in sorted(result, key=lambda x:int(x)):
    print("mode",m,"count",len(result[m]))
