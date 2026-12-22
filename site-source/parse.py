"""Reads the plain-text content files and turns them into page data."""
import re, html, pathlib
HERE = pathlib.Path(__file__).parent
CODES = {'AG':'Agric. Code','BC':'Bus. & Com. Code','BO':'Bus. Orgs. Code','CP':'Civ. Prac. & Rem. Code','CR':'Code Crim. Proc.','ED':'Educ. Code','EL':'Elec. Code','ES':'Est. Code','FA':'Fam. Code','FI':'Fin. Code','GV':"Gov't Code",'HS':'Health & Safety Code','HR':'Hum. Res. Code','IN':'Ins. Code','LA':'Lab. Code','LG':"Loc. Gov't Code",'NR':'Nat. Res. Code','OC':'Occ. Code','PW':'Parks & Wild. Code','PE':'Penal Code','PR':'Prop. Code','TX':'Tax Code','TN':'Transp. Code','UT':'Util. Code','WA':'Water Code'}
FULL = {'AG':'Agriculture Code','BC':'Business and Commerce Code','BO':'Business Organizations Code','CP':'Civil Practice and Remedies Code','CR':'Code of Criminal Procedure','ED':'Education Code','EL':'Election Code','ES':'Estates Code','FA':'Family Code','FI':'Finance Code','GV':'Government Code','HS':'Health and Safety Code','HR':'Human Resources Code','IN':'Insurance Code','LA':'Labor Code','LG':'Local Government Code','NR':'Natural Resources Code','OC':'Occupations Code','PW':'Parks and Wildlife Code','PE':'Penal Code','PR':'Property Code','TX':'Tax Code','TN':'Transportation Code','UT':'Utilities Code','WA':'Water Code'}
AM = {'1':'I','4':'IV','5':'V','14':'XIV'}
ROM = {'1':'I','3':'III','5':'V','8':'VIII','11':'XI','16':'XVI'}
def slugify(s): return re.sub(r'[^a-z0-9]+','-',s.lower().replace("'",'')).strip('-')
def cite(tok):
    """-> dict(kind,label,url,gloss,sort,code,sec)"""
    tok=tok.strip(); gloss=''
    if ' = ' in tok: tok,gloss=[x.strip() for x in tok.split(' = ',1)]
    d={'gloss':gloss,'code':None,'sec':None}
    k,_,r=tok.partition(' '); r=r.strip()
    if k in CODES:
        base=re.match(r'[0-9]+[A-Z]*\.[0-9A-Za-z]+(?:-[0-9a-z]+)?',r).group(0)
        ch=base.split('.')[0]
        d.update(kind='tx',code=k,sec=base,group=FULL[k],url=f'https://statutes.capitol.texas.gov/?tab=1&code={k}&chapter={k}.{ch}&artSec={base}',
                 label=(f'Tex. {CODES[k]} art. {r}' if k=='CR' else f"Tex. {CODES[k]} § {r}"))
    elif k=='CN':
        a,s=r.split(' ',1); d.update(kind='const',group='Texas Constitution',label=f'Tex. Const. art. {ROM[a]}, § {s}',url=f'https://statutes.capitol.texas.gov/?tab=1&code=CN&chapter=CN.{a}&artSec=',code='CN',sec=f'{a} {s}')
    elif k=='USA': d.update(kind='us',group='United States Constitution',label=f'U.S. Const. amend. {AM[r]}',url=f'https://constitution.congress.gov/constitution/amendment-{r}/')
    elif k=='USC':
        t,s=r.split(' ',1); b=re.match(r'[0-9a-z\-]+',s).group(0); d.update(kind='us',group='United States Code',label=f'{t} U.S.C. § {s}',url=f'https://www.law.cornell.edu/uscode/text/{t}/{b}')
    elif k=='CFR':
        t,s=r.split(' ',1); b=re.match(r'[0-9a-z.\-]+',s).group(0); d.update(kind='us',group='Code of Federal Regulations',label=f'{t} C.F.R. § {s}',url=f'https://www.ecfr.gov/current/title-{t}/section-{b}')
    elif k=='TAC':
        t,s=r.split(' ',1); b=re.match(r'[0-9.]+',s).group(0); d.update(kind='tac',group='Texas Administrative Code',label=f'{t} Tex. Admin. Code § {s}',url=f'https://www.law.cornell.edu/regulations/texas/{t}-Tex-Admin-Code-SS-'+b.replace('.','-'))
    elif k=='US':
        v,n=r.split(' ',1); a,b=v.split('/'); m=re.match(r'(.*) \((\d{4})\)$',n); d.update(kind='case',group='United States Supreme Court',label=f'{m[1]}, {a} U.S. {b} ({m[2]})',url=f'https://supreme.justia.com/cases/federal/us/{a}/{b}/')
    elif k=='USD':
        v,n=r.split(' ',1); d.update(kind='case',group='United States Supreme Court',label=n,url=f'https://supreme.justia.com/cases/federal/us/{v}/')
    elif k in('F3','SW2','SW3'):
        v,n=r.split(' ',1); a,b=v.split('/'); rep={'F3':'F.4th' if 'F.4th' in n else 'F.3d','SW2':'S.W.2d','SW3':'S.W.3d'}[k]
        d.update(kind='case',group='Texas and Fifth Circuit courts',label=n,url=f'https://www.courtlistener.com/c/{rep}/{a}/{b}/')
    elif k=='TRCP':
        s,_,n=r.partition(' '); d.update(kind='rule',group='Texas court rules',label=f'Tex. R. Civ. P. {s}',url='https://www.txcourts.gov/rules-forms/rules-standards/'); d['gloss']=n.strip() or gloss
    elif k=='URL':
        n,u=[x.strip() for x in r.split('|')]; d.update(kind='doc',group='Other sources',label=n,url=u)
    else: raise ValueError('cite? '+tok)
    return d
def inline(s):
    s=html.escape(s,quote=False)
    s=re.sub(r'\[([^\]]+)\]\(([^)\s]+(?:\([^)]*\)[^)\s]*)?)\)',lambda m:f'<a href="{m[2]}">{m[1]}</a>',s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<em>\1</em>',s)
    return s
def split_cites(line): return [c for c in re.split(r';\s*(?=(?:'+'|'.join(list(CODES)+['CN','USA','USC','CFR','TAC','US','USD','F3','SW2','SW3','TRCP','URL'])+r')\s)',line) if c.strip()]
def pages():
    out=[]
    for f in sorted((HERE/'content').glob('*.txt')):
        for raw in f.read_text(encoding='utf-8').split('\n=====\n'):
            head,body=raw.strip().split('\n---\n',1); p={}
            for l in head.splitlines():
                k,_,v=l.partition(':'); p[k.strip()]=v.strip()
            for k in('tools','seealso'): p[k]=[x.strip() for x in p.get(k,'').split(',') if x.strip()]
            p['qs']=[]
            for chunk in re.split(r'^## ',body,flags=re.M)[1:]:
                lines=chunk.split('\n'); q={'q':lines[0].strip(),'short':'','cites':[],'lines':[]}
                for l in lines[1:]:
                    if l.startswith('> '): q['short']=l[2:].strip()
                    elif l.startswith('@ '): q['cites']+=[cite(c) for c in split_cites(l[2:])]
                    else: q['lines'].append(l)
                q['id']=slugify(q['q']); assert q['short'],q['q']; assert q['cites'],q['q']; p['qs'].append(q)
            out.append(p)
    return out
if __name__=='__main__':
    ps=pages(); print(len(ps),'pages',sum(len(p['qs']) for p in ps),'answers')
    s={}
    for p in ps:
        for q in p['qs']:
            for c in q['cites']:
                if c['kind']=='tx': s.setdefault(c['code']+'.'+c['sec'].split('.')[0],set()).add(c['sec'])
    print(sum(len(v) for v in s.values()),'Texas sections')
    print(';'.join(k+':'+' '.join(sorted(v)) for k,v in sorted(s.items())))
