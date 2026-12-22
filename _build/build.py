import json,os,re,html,shutil,statistics,time
BUILD=str(int(time.time()))
OUT='../site/'
SITE_URL=os.environ.get('SITE_URL','').rstrip('/')
EMAIL=os.environ.get('CONTACT_EMAIL','CONTACT_EMAIL_MISSING')
YTID=json.load(open('videos.json'))
E=lambda s: html.escape(s,quote=True)
def W(path,s):
    s=s.replace('__EMAIL__',EMAIL)
    open(path,'w').write(s)
P=[
('casino','casino-barriere','Casino Barrière','AI film',('CASINO','BARRIÈRE'),'When AI meets cinematic storytelling',[('Client','Casino Barrière'),('Role','AI creative maker'),('Format','AI film'),('Deadline','1 week')],True),
('lvmh','lvmh','LVMH','Motion design',('LV','MH'),'48h to kickstart a diversity & inclusion conversation',[('Client','LVMH'),('Role','Art direction & motion design'),('Format','Internal teaser video'),('Deadline','48 hours')],True),
('citroen','citroen','Citroën','Film',('CIT','ROËN'),'Citroën C3 YOU! TV film',[('Client','Citroën (BETC)'),('Role','Art direction'),('Format','TV film')],True),
('danone','danone','Danone','Motion design',('DAN','ONE'),'Rallying teams around a protein ambition',[('Client','Danone'),('Role','Art direction & motion design'),('Format','Internal film'),('Deadline','3 days')],True),
('overall','overall','OverAll','Social media',('OVER','ALL'),'Content creation on social media: what I do best',[('Format','Stories, Reels, posts'),('Location','Annecy, remote worldwide')],False),
('doctissimo','doctissimo','Doctissimo','Motion design',('DOCTIS','SIMO'),"Awareness video for International Women's Day",[('Client','Doctissimo'),('Role','Art direction & motion design'),('Format','Awareness video')],True),
('lrp-social','la-roche-posay-social-media','La Roche-Posay','Social media',('LRP','LRP'),'Instagram creative & motion lead',[('Client','La Roche-Posay International'),('Role','Art direction & motion design lead'),('Format','Instagram')],True),
('lrp-content','la-roche-posay-content-creation','La Roche-Posay','Content creation',('LRP','LRP'),'Interviews, events, backstage, content',[('Client','La Roche-Posay'),('Role','Filming, photo & post-production'),('Format','Backstage, interviews, events')],True),
('bnpp','bnp-paribas','BNP Paribas','Social media',('BNP','PARIBAS'),'Social creative maker for BNP Paribas',[('Client','BNP Paribas'),('Role','Art direction (freelance)'),('Format','Social media')],True),
('credit-agricole','credit-agricole','Crédit Agricole','Campagne 360',('CRÉDIT','AGRICOLE'),'A 360 campaign in three steps',[('Client','Crédit Agricole'),('Format','Campagne 360')],False),
('gaya','gaya','GAYA','Social media',('GA','YA'),'Social creative maker for GAYA.bike',[('Client','GAYA.bike'),('Role','Social creative maker'),('Format','Content creation & art direction')],True),
('yves-rocher','yves-rocher','Yves Rocher','Pitch digital',('YVES','ROCHER'),'A new graphic identity for a pitch',[('Client','Yves Rocher'),('Role','Social assets & print'),('Format','Pitch (BETC Fullsix)')],False),
('general-pop','general-pop','Général Pop','Pitch digital',('GENERAL','POP'),'An Instagram account to tease live concerts',[('Client','General Pop'),('Format','Instagram account')],False),
('europcar','europcar','Europcar','Film',('EUROP','CAR'),'TV films and social media content',[('Client','Europcar'),('Format','TV film & social media')],False),
('showreel','showreel','Showreel','Showreel',('SHOW','REEL'),'My journey as an art director',[('Format','Showreel'),('Location','Annecy, remote worldwide')],False),
]
N=len(P)
FIX=[('shooted','shot'),('An then,','And then,'),('exemple','example'),('copyrighter','copywriter'),('the campagne','the campaign'),("it’s Instagram","its Instagram")]
LABEL_RE=re.compile(r'\b(CHALLENGE|ROLE|PROCESS & SOLUTION|RESULTS):')
NICE={'CHALLENGE':'Challenge','ROLE':'Role','PROCESS & SOLUTION':'Process & solution','RESULTS':'Results'}
CAPS={'the final video','the spot','showreel'}
DROP=('If you want to see more of my work','follow me')
def rel(d): return '../'*d if d else './'
def clean(t):
    for a,b in FIX: t=t.replace(a,b)
    return re.sub(r'\s+',' ',t).strip()
def numlist(t):
    parts=re.split(r'(?:(?<=\s)|^)(\d)\.\s*(?=[A-Z])',t)
    if len(parts)>=7:
        return parts[0].strip(),[parts[i+1].strip() for i in range(1,len(parts)-1,2)]
    return None
def build_text(group):
    segs=[];titles=[];listmode=False
    def cur():
        if not segs: segs.append([None,[]])
        return segs[-1]
    for t in group:
        t=clean(t)
        if not t or any(t.startswith(d) for d in DROP): continue
        if len(t)<=32 and not LABEL_RE.search(t) and not t.endswith(':'):
            lab=t.rstrip('.'); titles.append(lab[0].upper()+lab[1:]); listmode=False; continue
        if listmode and len(t)<90 and not t.endswith('.'):
            b=cur()[1]
            if b and b[-1][0]=='ul': b[-1][1].append(t)
            else: b.append(('ul',[t]))
            continue
        listmode=False
        pieces=LABEL_RE.split(t)
        if pieces[0].strip(): cur()[1].append(('p',pieces[0].strip()))
        for k in range(1,len(pieces),2):
            segs.append([NICE[pieces[k]],[]]); body=pieces[k+1].strip()
            if body: segs[-1][1].append(('p',body))
        if t.endswith(':'): listmode=True
    for s in segs:
        nb=[]
        for kind,v in s[1]:
            if kind=='p':
                nl=numlist(v)
                if nl:
                    if nl[0]: nb.append(('p',nl[0]))
                    nb.append(('ol',nl[1])); continue
            nb.append((kind,v))
        s[1]=nb
    segs=[s for s in segs if s[1]]
    def sh(s,wide=False):
        h='<div class="seg%s">'%(' wide' if wide else '')
        if s[0]: h+='<h2 class="lbl">%s</h2>'%E(s[0])
        for kind,v in s[1]:
            if kind=='p': h+='<p>%s</p>'%E(v)
            else: h+='<%s>%s</%s>'%(kind,''.join('<li>%s</li>'%E(x) for x in v),kind)
        return h+'</div>'
    th=''.join('<h2 class="sec-title">%s</h2>'%E(x) for x in titles)
    if not segs: return th
    if len(segs)==1: return th+'<div class="txt">%s</div>'%sh(segs[0],True)
    return th+'<div class="txt">%s</div>'%''.join(sh(s) for s in segs)
def head(title,desc,depth,cls='',path=''):
    r=rel(depth)
    canon=('<link rel="canonical" href="%s/%s">'%(SITE_URL,path)) if SITE_URL else ''
    og=('<meta property="og:image" content="%s/img/og.jpg"><meta property="og:url" content="%s/%s">'%(SITE_URL,SITE_URL,path)) if SITE_URL else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#0E0E10">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta name="twitter:card" content="summary_large_image">
{og}{canon}
<link rel="icon" href="{r}favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="preload" href="{r}assets/fonts/anton-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<script>document.documentElement.className+=" js";try{{if(sessionStorage.getItem("ga-back")){{document.documentElement.className+=" bk"}}if(sessionStorage.getItem("ga-stage")){{document.documentElement.className+=" arrived";sessionStorage.removeItem("ga-stage")}}}}catch(e){{}}</script>
<link rel="stylesheet" href="{r}assets/style.css?v={BUILD}">
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to content</a>
'''
def header(depth,active=''):
    r=rel(depth)
    cw=' aria-current="page"' if active=='work' else ''
    ca=' aria-current="page"' if active=='about' else ''
    return ('<header class="hd"><a class="logo" href="%s" aria-label="Gautier Amory">'+LOGO+'</a>__TICKS__<nav class="nav" aria-label="Main"><a href="%s"%s>Work</a><a href="%sabout/"%s>About</a></nav></header>')%(r,r,cw,r,ca)
LOGO=''.join('<span style="--k:%d">%s</span>'%(i,'&nbsp;' if c==' ' else c) for i,c in enumerate('Gautier Amory'))
def ticks(a,total=N):
    return '<div class="ticks" aria-hidden="true">'+''.join('<i><s>%02d</s><s class="bx"></s><s>%02d</s></i>'%(k+1,total) for k in range(total))+'</div>'
FOOT='<footer class="ft"><div>Art director &amp; motion designer<br>Freelance &middot; Annecy &amp; Remote</div><div class="r"><a href="mailto:__EMAIL__">Email</a><a href="https://www.linkedin.com/in/gautieramory/" rel="noopener">LinkedIn</a></div></footer>'
CURTAIN='<script>try{var g=sessionStorage.getItem("ga-grow");if(g){sessionStorage.removeItem("ga-grow");var c=document.createElement("div");c.className="curtain";c.setAttribute("aria-hidden","true");var im=new Image();im.src=g;im.alt="";c.appendChild(im);document.body.appendChild(c)}}catch(e){}</script>'
PLAY='<svg viewBox="0 0 30 30" aria-hidden="true"><path d="M9 5 L25 15 L9 25 Z" fill="#fff"/></svg>'
def ARR(d): return '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="%s"/></svg>'%('M13 3 L6 10 L13 17' if d=='l' else 'M7 3 L14 10 L7 17')
def vlabel(w,h):
    r=w/h
    return 'v' if r<0.7 else ('p' if r<1.1 else 'l')
OLDK={'showreel'}
OLDTAG='<span class="old" aria-hidden="true">(old)</span>'
def make_runs(items):
    runs=[];buf=[]
    for it in items:
        if it['type']=='txt':
            if buf: runs.append(('media',buf)); buf=[]
            if runs and runs[-1][0]=='txt': runs[-1][1].append(it['text'])
            else: runs.append(('txt',[it['text']]))
        else: buf.append(it)
    if buf: runs.append(('media',buf))
    out=[]
    for kind,v in runs:
        if kind=='txt': out.append((kind,v)); continue
        g=[]
        for it in v:
            c='V' if it['type']=='yt' else 'S'   # loops go with neighbours: treat as S unless alone w/ yt
            if it['type']=='loop': c=g[-1][0] if g else 'S'
            if g and g[-1][0]==c: g[-1][1].append(it)
            else: g.append([c,[it]])
        for c,l in g: out.append(('media',(c,l)))
    return out
def media_html(c,l,name,type_,depth,cap):
    r=rel(depth); n=len(l)
    def alt(i): return '%s, %s, %s %d'%(name,type_,'video' if l[i]['type']=='yt' else 'visual',i+1)
    def mk(prefix=True):
        out=[]
        for i,x in enumerate(l):
            d={'t':x['type'],'alt':alt(i),'w':x['w'],'h':x['h']}
            if x['type']=='img': d['src']=r+x['src']
            elif x['type']=='loop': d['src']=r+x['src']; d['poster']=r+x['poster']
            else: d['poster']=r+x['poster']; d['id']=YTID.get(x['file'],'')
            out.append(d)
        return out
    items=mk()
    js='<script type="application/json" class="items">%s</script>'%json.dumps(items,ensure_ascii=False).replace('</','<\\/')
    kinds=[vlabel(x['w'],x['h']) for x in l]
    if n==1:
        x=l[0]; k=kinds[0]; wrap={'v':' v','p':' p','l':''}[k]
        if x['type']=='yt':
            idv=YTID.get(x['file'],''); pend='' if idv else ' pending'
            src_attr='data-yt'
            if idv.startswith('local:'): src_attr='data-src'; idv=r+idv[6:]
            return f'<div class="blk"><div class="vwrap{wrap}"><div class="player{pend}" style="--ar:{x["h"]/x["w"]*100:.3f}%" {src_attr}="{idv}" data-title="{E(name)}" role="button" tabindex="{0 if idv else -1}" aria-label="Play video: {E(name)}"><img src="{r}{x["poster"]}" alt="" width="{x["w"]}" height="{x["h"]}" loading="lazy" decoding="async"><span class="shade"></span><span class="play">{PLAY}</span>{("<span class=cp>%s</span>"%E(cap)) if cap else ""}{"" if idv else "<span class=soon>Video soon</span>"}</div></div></div>'
        if x['type']=='loop':
            return f'<div class="blk"><div class="vwrap{wrap}"><figure class="fig"><video data-loop muted loop playsinline preload="none" poster="{r}{x["poster"]}" width="{x["w"]}" height="{x["h"]}" aria-label="{E(alt(0))}"><source src="{r}{x["src"]}" type="video/mp4"></video></figure></div></div>'
        por=' por' if x['w']/x['h']<1.1 else ''
        return f'<div class="blk"><figure class="fig single{por}"><img src="{r}{x["src"]}" alt="{E(alt(0))}" width="{x["w"]}" height="{x["h"]}" loading="lazy" decoding="async"></figure></div>'
    has_yt=any(x['type']=='yt' for x in l)
    if not has_yt:
        landscape=sum(1 for k in kinds if k=='l')/n
        if n>=4 and landscape>=0.8:
            sar=min(max(statistics.median([x['w']/x['h'] for x in l]),1.2),2.0)
            th=''.join('<button class="th" type="button" aria-label="Frame %d"%s><img src="%s%s" alt="" loading="lazy" width="62" height="35"></button>'%(i+1,' aria-current="true"' if i==0 else '',r,(x.get('small') or x.get('poster') or x['src'])) for i,x in enumerate(l))
            f=l[0]
            st='<video muted loop playsinline autoplay src="%s%s" poster="%s%s"></video>'%(r,f['src'],r,f['poster']) if f['type']=='loop' else '<img src="%s%s" alt="%s" width="%d" height="%d" decoding="async">'%(r,f['src'],E(alt(0)),f['w'],f['h'])
            return f'<div class="blk show" data-show style="--sar:{round(sar*100)}/100" role="group" aria-label="{E(name)} gallery">{js}<div class="mn"><div class="st">{st}</div><div class="side"><span class="num" aria-live="polite">01<span> / {n:02d}</span></span><p class="hp">Use the arrows, your keyboard or swipe to move through the frames.</p><div class="ctl"><button class="arr p" type="button" aria-label="Previous">{ARR("l")}</button><button class="arr n" type="button" aria-label="Next">{ARR("r")}</button></div></div></div><div class="ths">{th}</div></div>'
        if n<=3 and landscape>=0.8:
            cells=''.join('<figure class="fig"><img src="%s%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async"></figure>'%(r,x['src'],E(alt(i)),x['w'],x['h']) if x['type']=='img' else '<figure class="fig"><video data-loop muted loop playsinline preload="none" poster="%s%s"><source src="%s%s" type="video/mp4"></video></figure>'%(r,x['poster'],r,x['src']) for i,x in enumerate(l))
            return f'<div class="blk"><div class="grid{n}">{cells}</div></div>'
        wstyle=''
        cls='wall stag'+(' w45' if statistics.median([x['w']/x['h'] for x in l])>=0.7 else '')
        _rs=[x['w']/x['h'] for x in l]
        if name=='Doctissimo': cls='wall uni'; wstyle=' style="--c:6;--ct:3;--cm:3"'
        elif max(_rs)-min(_rs)<0.02 and n>=4:
            _c=next((c for c in (4,5,3,6) if n%c==0),0)
            if _c:
                _cm=2 if n%2==0 else (3 if n%3==0 else 2)
                cls='wall uni'; wstyle=' style="--c:%d;--ct:%d;--cm:%d"'%(_c,min(_c,3),_cm)
    else:
        wstyle=''
        cls='wall vid'+(' h' if all(k=='l' for k in kinds) else '')+(' few' if n<=3 and not all(k=='l' for k in kinds) else '')
    tiles=''
    for i,x in enumerate(l):
        tcls='t'+(' l' if kinds[i]=='l' else '')
        if x['type']=='yt':
            idv=YTID.get(x['file'],''); href=('https://youtu.be/%s'%idv) if idv else r+x['poster']
            tiles+=f'<a class="{tcls}{"" if idv else " pend"}" style="--r:{x["w"]/x["h"]:.4f};aspect-ratio:{x["w"]}/{x["h"]};--pt:{x["h"]/x["w"]*100:.2f}%" href="{href}" aria-label="Play: {E(alt(i))}"><img src="{r}{x["poster"]}" alt="" width="{x["w"]}" height="{x["h"]}" loading="lazy" decoding="async"><span class="play">{PLAY}</span></a>'
        elif x['type']=='loop':
            tiles+=f'<a class="{tcls}" style="--r:{x["w"]/x["h"]:.4f};aspect-ratio:{x["w"]}/{x["h"]};--pt:{x["h"]/x["w"]*100:.2f}%" href="{r}{x["src"]}" aria-label="Open: {E(alt(i))}"><video data-loop muted loop playsinline preload="none" poster="{r}{x["poster"]}" width="{x["w"]}" height="{x["h"]}"><source src="{r}{x["src"]}" type="video/mp4"></video></a>'
        else:
            sm=x.get('small') or x['src']
            tiles+=f'<a class="{tcls}" style="--r:{x["w"]/x["h"]:.4f};aspect-ratio:{x["w"]}/{x["h"]};--pt:{x["h"]/x["w"]*100:.2f}%" href="{r}{x["src"]}" aria-label="Open: {E(alt(i))}"><img src="{r}{sm}" alt="{E(alt(i))}" width="{x["w"]}" height="{x["h"]}" loading="lazy" decoding="async"></a>'
    return f'<div class="blk"><div class="{cls}"{wstyle} data-wall>{js}{tiles}</div></div>'
def project_page(i):
    key,slug,name,type_,big,sub,meta,hl=P[i]
    items=json.load(open('sb_%s.json'%key))
    if key=='citroen': items=[x for x in items if x.get('src')!='img/citroen-01.jpg']
    if hl:
        for n,x in enumerate(items):
            if x['type']=='txt': items.pop(n); break
    parts=[]
    for kind,v in make_runs(items):
        if kind=='txt':
            rest=[]
            for t in v:
                ct=clean(t)
                big_sub=ct.lower().startswith('my main skill')
                if big_sub: ct=re.sub(r'\bi\b','I',ct); ct=ct[0].upper()+ct[1:]
                if ct.lower() in CAPS: parts.append(('cap',ct))
                elif big_sub or len(ct)<=32 and not LABEL_RE.search(ct) and not ct.endswith(':'):
                    if rest: parts.append(('txt',rest)); rest=[]
                    parts.append(('title',ct))
                else: rest.append(t)
            if rest: parts.append(('txt',rest))
        else: parts.append(('media',v))
    for j,(k,v) in enumerate(parts):
        if k=='media' and v[0]=='V' and len(v[1])==1 and j+1<len(parts) and parts[j+1][0]=='cap':
            parts=[parts[j],parts[j+1]]+parts[:j]+parts[j+2:]; break
    body='';pt='';last_txt_start=-1
    for n,(kind,v) in enumerate(parts):
        if kind=='title': pt=v[0].upper()+v[1:].rstrip('.')
        elif kind=='txt': last_txt_start=len(body); body+=build_text(v)
        elif kind=='media':
            c,l=v; capt=parts[n+1][1] if n+1<len(parts) and parts[n+1][0]=='cap' else ''
            split_txt=''
            if key=='citroen' and len(l)==1 and l[0]['type']=='img' and last_txt_start>=0: split_txt=body[last_txt_start:]; body=body[:last_txt_start]
            if pt:
                lab='Creative process \u2014 storyboard' if pt.lower()=='creative process' else pt
                body+='<h2 class="sec-title">%s</h2>'%E(lab); pt=''
            if split_txt:
                x=l[0]; body+='<div class="blk split"><figure class="fig single"><img src="%s%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async"></figure><div class="sp-t">%s</div></div>'%(rel(2),x['src'],E(name+', '+type_+', sketch'),x['w'],x['h'],split_txt)
            else: body+=media_html(c,l,name,type_,2,capt)
    if pt: body+='<h2 class="sec-title">%s</h2>'%E(pt)
    d=2; r=rel(d); prv=P[(i-1)%N]; nxt=P[(i+1)%N]
    def pn(p,cls,lab):
        return f'<a class="{cls}" href="{r}work/{p[1]}/"><span class="th"><img src="{r}img/thumb-{p[0]}.jpg?v={BUILD}" alt="" loading="lazy" width="76" height="96"></span><span><small>{lab}</small><strong>{E(p[2])}</strong></span></a>'
    meta_h=''.join('<div><dt>%s</dt><dd>%s</dd></div>'%(E(a),E(b)) for a,b in meta)
    ld=json.dumps({"@context":"https://schema.org","@type":"CreativeWork","name":'%s, %s'%(name,type_),"author":{"@type":"Person","name":"Gautier Amory"},"description":sub},ensure_ascii=False)
    lt,rt=big
    nn=max(len(lt),len(rt),2)
    ml,mr=lt,rt
    if lt==rt:
        _w=name.replace('-',' ').upper().split(); ml=' '.join(_w[:-1]) or lt; mr=_w[-1]
    OLDSP='<span class="old">(OLD)</span>' if key in OLDK else ''
    rows=''.join('<div><span class="k">%s</span><dt>%s</dt><dd>%s</dd></div>'%(chr(65+k),E(x),E(y)) for k,(x,y) in enumerate(meta[:4]))
    back='<a class="back" href="%s#%s"><i>&times;</i><span>Projects</span></a>'%(r,slug)
    ld=json.dumps({"@context":"https://schema.org","@type":"CreativeWork","name":'%s, %s'%(name,type_),"author":{"@type":"Person","name":"Gautier Amory"},"description":sub},ensure_ascii=False)
    h=head('%s, %s | Gautier Amory'%(name,type_),'%s. %s by Gautier Amory, art director and motion designer near Annecy.'%(sub,type_),d,path='work/%s/'%slug)
    h+=header(d,'work').replace('__TICKS__',back)
    h+=f'''<main id="main"><section class="phero stg" style="--n:{nn};--len:{len(name)};--ml:{max(len(ml),len(mr),3)}"><h1 class="pname" aria-label="{E(name)}"><span class="o">{E(name)}</span><span class="t"><span>{E(ml)}</span> <span>{E(mr)}</span></span>{OLDSP}</h1><div class="big l" data-t="{E(lt)}" aria-hidden="true">{E(lt)}</div><figure class="frame"><img class="cur" src="{r}img/thumb-{key}.jpg?v={BUILD}" alt="{E(name)}, {E(type_)}"></figure><div class="big r" data-t="{E(rt)}"{" data-old=1" if key in OLDK else ""} aria-hidden="true">{E(rt)}</div><dl class="pi-l">{rows}</dl><p class="pi-r">{E(sub)}</p><a class="expl" href="#content"><span class="u">Explore</span><i class="ln"></i><b>+</b></a></section>
<div id="content" class="pj">
{body}
<nav class="pn" aria-label="Projects">{pn(prv,"p","Previous")}{pn(nxt,"n","Next")}</nav></div></main>
{FOOT}
<script type="application/ld+json">{ld}</script>
<script src="{r}assets/main.js?v={BUILD}" defer></script></body></html>'''
    os.makedirs(OUT+'work/'+slug,exist_ok=True); W(OUT+'work/'+slug+'/index.html',h)
def home():
    proj=[{'name':p[2],'type':p[3],'slug':p[1],'url':'work/%s/'%p[1],'thumb':'img/thumb-%s.jpg?v='%p[0]+BUILD,'big':list(p[4]),'old':p[0] in OLDK} for p in P]
    sl=''.join(f'<li class="slice" style="--i:{i}"><a href="{p["url"]}"><img src="{p["thumb"]}" alt="{E(p["name"])}, {E(p["type"])}" width="100" height="400" loading="{"eager" if i<10 else "lazy"}" decoding="async" draggable="false"></a><span class="lb"><b>{i+1:02d} &mdash; {E(p["name"])}</b><span>{E(p["type"])}</span></span></li>' for i,p in enumerate(proj))
    ls=''.join(f'<li><a href="{p["url"]}"><span class="n">{i+1:02d}</span><span class="th"><img src="{p["thumb"]}" alt="" width="76" height="96" loading="lazy"></span><span class="nm">{E(p["name"])}<span class="ty">{E(p["type"])}</span></span></a></li>' for i,p in enumerate(proj))
    ld=json.dumps({"@context":"https://schema.org","@type":"Person","name":"Gautier Amory","jobTitle":"Art director & motion designer","email":"mailto:__EMAIL__","sameAs":["https://www.linkedin.com/in/gautieramory/"],"address":{"@type":"PostalAddress","addressLocality":"Annecy","addressCountry":"FR"}},ensure_ascii=False)
    h=head('Gautier Amory | Art director & motion designer, Annecy & remote','Freelance art director and motion designer based near Annecy. Brand, social and motion for luxury, beauty, banking and automotive. Available in Annecy or remotely.',0,'dark',path='')
    h+='<div class="home">'+header(0,'work').replace('__TICKS__',ticks(1))
    h+=f'<main id="main" class="stage"><div class="strip"><ol class="track" aria-label="Selected work">{sl}</ol></div><div class="hint" aria-hidden="true">Scroll or drag</div></main><ol class="list" aria-label="Selected work">{ls}</ol><div class="open stg" aria-live="polite"></div>{FOOT}</div>'
    pj=json.dumps(proj,ensure_ascii=False).replace("</","<\\/")
    h+=f'<script>window.GA_PROJECTS={pj};</script><script>(function(){{try{{var g=sessionStorage.getItem("ga-back");if(!g)return;g=JSON.parse(g);var P=window.GA_PROJECTS||[],t="";for(var i=0;i<P.length;i++)if(P[i].slug===g.slug)t=P[i].thumb;if(!t)return;var d=document.createElement("div");d.className="fly pre";d.style.cssText="left:"+g.l+"px;top:"+g.t+"px;width:"+g.w+"px;height:"+g.h+"px";var m=new Image();m.alt="";m.src=t;d.appendChild(m);document.body.appendChild(d)}}catch(e){{}}}})()</script><script type="application/ld+json">{ld}</script><script src="assets/main.js" defer></script></body></html>'
    W(OUT+'index.html',h)
def about():
    d=1;r='../'
    h=head('About | Gautier Amory','Art director and motion designer based near Annecy. Five years at BETC Fullsix, then freelance for 20+ clients. Available in Annecy or remotely.',d,'dark pg-about',path='about/')
    h+='<div style="position:relative">'+header(d,'about').replace('__TICKS__','')+f'''<main id="main" class="about"><div class="ph"><img src="{r}img/about-illustration.jpg" alt="Illustration of Gautier with sunglasses and a blue bucket hat, surrounded by app and sport icons" width="787" height="1400"></div><div class="tx"><div class="eyebrow">About</div><h1>Art director &amp; motion designer</h1>
<p class="bio">Based near Annecy, working with brands and agencies from Annecy or fully remote. Five years in agency at BETC Fullsix, then freelance for 20+ clients across luxury, beauty, banking and automotive. Brand, social and motion, from the first idea to the final export. Off screen: trail and ultra running.</p>
<div class="cols"><div><h2>Services</h2><ul><li>Art direction</li><li>Motion design</li><li>Brand &amp; social</li><li>AI film</li></ul></div><div><h2>Selected clients</h2><ul><li>LVMH, Citro&euml;n, Danone</li><li>La Roche-Posay, Doctissimo</li><li>BNP Paribas, Cr&eacute;dit Agricole</li><li>Yves Rocher, Europcar</li></ul></div></div>
<div class="get"><h2>Get in touch</h2><a class="mail" href="mailto:__EMAIL__">__EMAIL__</a><a class="in" href="https://www.linkedin.com/in/gautieramory/" rel="noopener">LinkedIn</a></div></div></main></div>
<footer class="ft"><div>Freelance &middot; Annecy &amp; Remote</div><div class="r"></div></footer></body></html>'''
    os.makedirs(OUT+'about',exist_ok=True); W(OUT+'about/index.html',h)
def nf():
    h=head('Page not found | Gautier Amory','Page not found',0,'dark')
    h=h.replace('href="./','href="/').replace('href="assets/','href="/assets/').replace('href="favicon','href="/favicon').replace('href="apple','href="/apple')
    h+='<header class="hd"><a class="logo" href="/">Gautier Amory</a><span></span><nav class="nav"><a href="/">Work</a><a href="/about/">About</a></nav></header><main id="main" class="nf"><h1>404</h1><p>This page does not exist.</p><p><a href="/" style="border-bottom:1.5px solid #6F82FF">Back to the work</a></p></main></body></html>'
    W(OUT+'404.html',h)
for i in range(N): project_page(i)
home(); about(); nf()
os.makedirs(OUT+'assets',exist_ok=True)
shutil.copy('style.css',OUT+'assets/style.css'); shutil.copy('main.js',OUT+'assets/main.js')
W(OUT+'favicon.svg','<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#0E0E10"/><text x="32" y="44" text-anchor="middle" font-family="Impact,Arial Narrow,sans-serif" font-size="34" fill="#EFEDE8">GA</text></svg>')
W(OUT+'robots.txt','User-agent: *\nAllow: /\n'+('Sitemap: %s/sitemap.xml\n'%SITE_URL if SITE_URL else ''))
if SITE_URL:
    urls=['','about/']+['work/%s/'%p[1] for p in P]
    W(OUT+'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>%s/%s</loc></url>'%(SITE_URL,u) for u in urls)+'</urlset>')
W(OUT+'_headers','''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Content-Security-Policy: default-src 'self'; img-src 'self' data:; media-src 'self'; font-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; frame-src https://www.youtube-nocookie.com; object-src 'none'; base-uri 'self'; form-action 'none'
/assets/*
  Cache-Control: public, max-age=604800
/img/*
  Cache-Control: public, max-age=2592000
/media/*
  Cache-Control: public, max-age=2592000
''')
print('built',N,'projects; email set:',EMAIL!='CONTACT_EMAIL_MISSING')
