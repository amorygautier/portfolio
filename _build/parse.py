import re,html,json,glob,os,urllib.parse
SRC='../_source/'
SLUG={'casino':'casino-barrire-ai-film','lvmh':'lvmh','citroen':'citroen','danone':'danone','overall':'social','doctissimo':'dolcissimo','lrp-social':'la-roche-posay','lrp-content':'la-roche-posay-content-creation','bnpp':'bnpp','credit-agricole':'project-four-yjynj-5wrf4','gaya':'gaya','yves-rocher':'project-three-8zgh7-7tgtb','general-pop':'nouvel-lment-de-portfolio','europcar':'europcar','showreel':'project-one-ephnc-cfts4'}
def local_img(url):
    m=re.search(r'/content/v1/[0-9a-f]+/([0-9a-f]{8})-[0-9a-f-]+/(.+)$',url.split('?')[0])
    if not m: return None
    f=m.group(1)+'_'+m.group(2).replace('+','-')
    return f if os.path.exists(SRC+'media/images/'+f) else None
def parse(slug):
    s=open(SRC+f'pages/creative-work__{slug}.html').read()
    s=re.sub(r'<(script|style|noscript)[^>]*>.*?</\1>','',s,flags=re.S)
    i=s.find('Skip to Content'); s=s[i:]
    j=s.find('Previous'); 
    # cut at footer markers
    for mk in ['>Previous<','reach out']:
        k=s.find(mk)
        if k>0: s=s[:k] if mk!='>Previous<' else s[:k]
    toks=[]
    pat=re.compile(r'data-image="([^"]+)"|video\.squarespace-cdn\.com/content/v1/[0-9a-f]+/([0-9a-f-]{36})/|<(p|h\d|li)[^>]*>(.*?)</\3>',re.S)
    seen_i=set();seen_v=set()
    for m in pat.finditer(s):
        if m.group(1):
            f=local_img(html.unescape(m.group(1)))
            if f and f not in seen_i: seen_i.add(f); toks.append(('img',f))
        elif m.group(2):
            v=m.group(2)
            if v[:8] not in seen_v: seen_v.add(v[:8]); toks.append(('vid',v))
        else:
            t=html.unescape(re.sub(r'<[^>]+>',' ',m.group(4))); t=re.sub(r'\s+',' ',t).strip()
            if len(t)>2 and not t.startswith('Previous') and t!='0': toks.append(('txt',t))
    # videos absent from tokens (inside JSON attrs after the cut): add them
    M=json.load(open(SRC+'manifest.json'))['creative-work__'+slug]
    have={t[1][:8] for t in toks if t[0]=='vid'}
    for v in M.get('videos',[]):
        vid=v if isinstance(v,str) else v.get('id')
        if vid and vid[:8] not in have:
            pos=len(toks)
            for n,t in enumerate(toks):
                if t[0]=='txt' and t[1].lower().startswith('the final video'): pos=n;break
            toks.insert(pos,('vid',vid))
    out=[]
    for t in toks:
        if t[0]=='txt':
            x=re.split(r' (Next Next|Previous Previous)| Location Located',t[1])[0].strip()
            if x.lower() in ('the final video','the spot'): x=t[1].split(' Next')[0]
            t=('txt',x)
        out.append(t)
    return out
if __name__=='__main__':
    out={k:parse(v) for k,v in SLUG.items()}
    json.dump(out,open('blocks.json','w'),indent=1,ensure_ascii=False)
    for k,v in out.items():
        print(k,[t[0][0]+('' if t[0]!='txt' else str(len(t[1]))) for t in v][:60])
