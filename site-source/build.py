#!/usr/bin/env python3
"""Builds the Got Tea? site. Usage: python3 build.py [output folder]
Needs only Python 3. Edit content/*.txt and data.py, then run this again."""
import sys, json, html, shutil, pathlib, re, math
import parse, data
from parse import inline, slugify
HERE=pathlib.Path(__file__).resolve().parent
OUT=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'got-tea-karnes'
E=lambda s: html.escape(s,quote=True)
CHECKED='December 22, 2026'
NAV=[('rights.html','Know your rights','rights'),('taxes-benefits.html','Taxes and benefits','money'),('services.html','Government services','services'),('accountability.html','Hold government accountable','accountability'),('tools.html','Tools and letters','tools'),('investigations.html','Investigations','investigations')]
P=parse.pages(); BY={p['slug']:p for p in P}
TOOLNAMES={'records-request':'Build a records request','deadline-calculator':'Deadline calculator','letters':'Letter builder','jurisdiction-finder':'Who handles this?','tax-estimate':'Tax estimate','exemption-screen':'Exemption screener','comment-timer':'Three-minute comment timer','evidence-log':'Evidence log','worksheets':'Printable worksheets','candidate-calendar':'Candidate checklist'}
def toolurl(t): return {'worksheets':'worksheets.html','candidate-calendar':'worksheets.html#candidate-checklist'}.get(t,'tools.html#'+t)
def page(file,title,desc,body,nav='',scripts=(),pid='',noindex=False):
    items=''.join(f'<li><a href="{u}"{" aria-current=page" if k==nav else ""}>{n}</a></li>' for u,n,k in NAV)
    sc=''.join(f'<script defer src="assets/{s}"></script>' for s in ('site.js',)+tuple(scripts))
    full=title if 'Got Tea?' in title else f'{title} | Got Tea? Kenedy'
    doc=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(full)}</title>
<meta name="description" content="{E(desc)}">
<meta name="referrer" content="no-referrer">{'<meta name="robots" content="noindex">' if noindex else ''}
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="website">
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/besley-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
{sc}
</head>
<body data-page="{pid}">
<a class="skip" href="#main">Skip to content</a>
<header class="mast">
<div class="wrap mast-top"><a class="word" href="index.html">Got Tea?<span>Kenedy and Karnes County, Texas</span></a>
<form role="search" data-search="questions.html" action="questions.html"><label class="vh" for="mq">Search every answer</label><input id="mq" type="text" placeholder="Search every answer" autocomplete="off"><button>Search</button></form></div>
<nav class="nav" aria-label="Main"><div class="wrap"><ul>{items}<li class="tip"><a href="tip.html"{" aria-current=page" if nav=="tip" else ""}>Send a tip</a></li></ul></div></nav>
</header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<div class="cols"><div><a class="word" href="index.html">Got Tea?</a><p style="margin-top:14px;max-width:34ch">We help people in Kenedy and Karnes County understand their local government.</p></div>
<div><h2>Use it</h2><ul><li><a href="questions.html">All questions</a></li><li><a href="tools.html">Tools and letters</a></li><li><a href="worksheets.html">Printable worksheets</a></li><li><a href="directory.html">Karnes County directory</a></li></ul></div>
<div><h2>Check it</h2><ul><li><a href="law-library.html">Every law we cite</a></li><li><a href="about.html">Standards and corrections</a></li><li><a href="about.html#privacy">Privacy</a></li></ul></div>
<div><h2>Talk to us</h2><ul><li><a href="tip.html">Send a tip</a></li><li><a href="mailto:gotteakenedy@proton.me">gotteakenedy@proton.me</a></li><li><a href="investigations.html">Investigations</a></li></ul></div></div>
<div class="fine"><p><strong>This is education, not legal advice.</strong> We are not your lawyer. Laws, deadlines and phone numbers can change. Check the linked source, and talk to a licensed Texas lawyer before you make a big decision.</p><p>Got Tea? is not a government agency, a law firm or an emergency service. In an emergency call 911.</p></div>
</div></footer>
</body></html>'''
    assert '—' not in doc,(file,doc[doc.index('—')-60:doc.index('—')+40])
    (OUT/file).write_text(doc,encoding='utf-8')
def bars():
    m=max(r[1] for r in data.RATES); tot=sum(r[1] for r in data.RATES)
    rows=''.join(f'<tr title="{E(n)}: ${v:.4f} per $100, {v/tot*100:.1f} percent of the total"><td>{E(n)}</td><td class="b"><i style="width:{v/m*100:.1f}%"></i></td><td class="n">${v:.4f}</td></tr>' for n,v,_ in data.RATES)
    return f'''<figure><table class="bars"><caption class="vh">Tax rates that can apply to a home in Kenedy, in dollars per $100 of taxable value</caption><tbody>{rows}</tbody><tfoot><tr><td>All together</td><td></td><td class="n">${tot:.4f}</td></tr></tfoot></table><figcaption>Dollars per $100 of taxable value for a home inside the City of Kenedy and Kenedy ISD. Operating and debt rates are added together. Source: rates listed on the <a href="https://karnescad.org/">Karnes County Appraisal District</a> home page, read {CHECKED}. Your bill shows which districts you are in.</figcaption></figure>'''
def table(rows,cls=''):
    h=rows[0]; b=''.join('<tr>'+''.join(f'<td data-h="{E(re.sub("[*]","",h[i]))}">{inline(c)}</td>' for i,c in enumerate(r))+'</tr>' for r in rows[1:])
    return f'<div class="tbl"><table class="{cls}"><tr>'+''.join(f'<th scope="col">{inline(c)}</th>' for c in h)+f'</tr>{b}</table></div>'
def blocks(lines):
    out=[];i=0
    while i<len(lines):
        l=lines[i].rstrip()
        if not l: i+=1; continue
        if l[0]=='|':
            r=[]
            while i<len(lines) and lines[i].startswith('|'): r.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i+=1
            assert len({len(x) for x in r})==1,r[0]; out.append(table(r)); continue
        if re.match(r'\d+\. ',l):
            r=[]
            while i<len(lines) and re.match(r'\d+\. ',lines[i]): r.append(re.sub(r'^\d+\. ','',lines[i])); i+=1
            out.append('<ol class="steps">'+''.join(f'<li>{inline(x)}</li>' for x in r)+'</ol>'); continue
        if l.startswith('- '):
            r=[]
            while i<len(lines) and lines[i].startswith('- '): r.append(lines[i][2:]); i+=1
            out.append('<ul>'+''.join(f'<li>{inline(x)}</li>' for x in r)+'</ul>'); continue
        if l.startswith('$ '): out.append('<div class="local"><b>In Karnes County</b>'+(bars() if '{{taxbars}}' in l else f'<p>{inline(l[2:])}</p>')+'</div>')
        elif l.startswith('! '): out.append(f'<div class="warn"><b>Watch out</b><p>{inline(l[2:])}</p></div>')
        elif l.startswith('~ '): out.append(f'<div class="words"><b>Words you can use</b><p>{inline(l[2:])}</p><button type="button" class="btn line small" data-copy>Copy</button></div>')
        else: out.append(f'<p>{inline(l)}</p>')
        i+=1
    return '\n'.join(out)
def law(cites):
    return '<aside class="law" aria-label="Legal sources"><h3>The law</h3><ul>'+''.join(f'<li><a href="{E(c["url"])}">{E(c["label"])}</a>'+(f'<span>{E(c["gloss"])}</span>' if c['gloss'] else '')+'</li>' for c in cites)+'</ul></aside>'
def guide(p):
    g=next(x for x in data.GROUPS if x[0]==p['group'])
    qs=''.join(f'''<section class="qa" id="{q['id']}"><h2>{inline(q['q'])}</h2><div class="body"><p class="short"><span class="hl">{inline(q['short'])}</span></p>
{blocks(q['lines'])}
<p class="share"><a href="#{q['id']}">Copy a link to this answer</a></p></div>{law(q['cites'])}</section>''' for q in p['qs'])
    toc=''.join(f'<li><a href="#{q["id"]}">{inline(q["q"])}</a></li>' for q in p['qs'])
    see=''.join(f'<li><a href="{s}.html">{E(BY[s]["nav"])}</a></li>' for s in p['seealso'])
    tl=''.join(f'<li><a href="{toolurl(t)}">{E(TOOLNAMES[t])}</a></li>' for t in p['tools'])
    nxt='<section class="next">'+(f'<div><h2>Tools for this</h2><ul>{tl}</ul></div>' if tl else '')+f'<div><h2>Read next</h2><ul>{see}</ul></div><div><h2>Something wrong or missing?</h2><p>Tell us at <a href="mailto:gotteakenedy@proton.me">gotteakenedy@proton.me</a> and tell us which answer. We post corrections with a date.</p></div></section>'
    body=f'''<div class="head"><div class="wrap"><p class="crumb"><a href="{g[1]}">{g[2]}</a></p><h1>{inline(p['title'])}</h1><p class="dek">{inline(p['dek'])}</p>
<p class="meta">We checked Texas laws on the Legislature's website on {CHECKED}. This guide is for education and is not legal advice. <a href="#" data-print class="no-print">Print this page</a></p></div></div>
<div class="wrap guide"><details class="toc" open><summary>On this page</summary><ol>{toc}</ol></details><div>{qs}{nxt}</div></div>'''
    page(p['slug']+'.html',p['nav'],p['dek'],body,p['group'])
def hub(g):
    k,f,n,t,d=g
    s=''.join(f'''<section class="qgroup"><div><h2><a href="{p['slug']}.html">{E(p['nav'])}</a></h2></div><div><p style="max-width:66ch">{inline(p['dek'])}</p><ul>'''+''.join(f'<li><a href="{p["slug"]}.html#{q["id"]}">{inline(q["q"])}</a></li>' for q in p['qs'])+'</ul></div></section>' for p in P if p['group']==k)
    page(f,n,d,f'<div class="head"><div class="wrap"><h1>{t}</h1><p class="dek">{d}</p></div></div><div class="wrap" style="padding-top:34px;padding-bottom:60px">{s}</div>',k)
def karnes_map():
    ring=[[-98.1908,28.8824],[-97.7278,29.2217],[-97.6129,29.1100],[-97.7565,29.0069],[-97.5735,28.8136],[-97.7780,28.6676],[-97.8247,28.6702],[-97.9144,28.7200],[-98.0042,28.6899],[-98.0975,28.7870]]
    S=900;x=lambda lon:(lon+98.2)*.8755*S+28;y=lambda lat:(29.232-lat)*S+22
    pt=lambda a:' '.join(f'{x(p[0]):.1f},{y(p[1]):.1f}' for p in a)
    towns={'Kenedy':(-97.8486,28.8192,-68,14),'Karnes City':(-97.9008,28.8850,-98,14),'Runge':(-97.7133,28.8836,-14,-26),'Falls City':(-98.0200,28.9819,-28,-28),'Panna Maria':(-97.8972,28.9558,10,-9),'Helena':(-97.8234,28.9533,12,4),'Gillett':(-97.7930,29.1400,11,5)}
    KC,KE,RU,FC,HE,GI,PM=[towns[k][:2] for k in('Karnes City','Kenedy','Runge','Falls City','Helena','Gillett','Panna Maria')]
    roads=[[(-98.065,28.995),FC,KC,KE,(-97.803,28.674)],[(-97.955,28.703),KE,RU,(-97.655,28.912)],[KC,PM,(-97.945,29.058)],[KC,HE,GI,(-97.748,29.208)],[KE,(-97.735,28.76),(-97.70,28.727)]]
    river=[(-98.058,28.978),(-98.02,28.965),(-97.96,28.975),(-97.905,28.972),(-97.85,28.94),(-97.80,28.915),(-97.75,28.872),(-97.69,28.868),(-97.64,28.835),(-97.60,28.793)]
    def smooth(a):
        q=[(x(p[0]),y(p[1])) for p in a];d=f'M{q[0][0]:.1f},{q[0][1]:.1f}'
        for i in range(1,len(q)-1): d+=f' Q{q[i][0]:.1f},{q[i][1]:.1f} {(q[i][0]+q[i+1][0])/2:.1f},{(q[i][1]+q[i+1][1])/2:.1f}'
        return d+f' L{q[-1][0]:.1f},{q[-1][1]:.1f}'
    lab=[('US 181',-97.975,28.925,-48,8),('SH 72',-97.785,28.848,4,16),('SH 123',-97.925,29.02,8,0),('SH 80',-97.805,29.05,9,0),('SH 239',-97.79,28.785,8,-2)]
    faint=[('Wilson',-98.17,29.12),('Gonzales',-97.655,29.21),('DeWitt',-97.60,29.0),('Goliad',-97.655,28.715),('Bee',-97.86,28.632),('Atascosa',-98.205,28.79)]
    return f'''<svg class="map" viewBox="0 0 560 580" role="img" aria-label="Schematic map of Karnes County with its towns, main highways and the San Antonio River">
<polygon class="co" points="{pt(ring)}"/><path class="rv" d="{smooth(river)}"/>{''.join(f'<polyline class="rd" points="{pt(r)}"/>' for r in roads)}
{''.join(f'<circle class="halo" cx="{x(v[0]):.1f}" cy="{y(v[1]):.1f}" r="19"/>' for k,v in towns.items() if k in('Kenedy','Karnes City','Runge','Falls City'))}
{''.join(f'<circle cx="{x(v[0]):.1f}" cy="{y(v[1]):.1f}" r="{5.5 if k in("Kenedy","Karnes City","Runge","Falls City") else 3.5}"/><text x="{x(v[0])+v[2]:.1f}" y="{y(v[1])+v[3]:.1f}">{k}</text>' for k,v in towns.items())}
{''.join(f'<text class="rl" x="{x(a)+dx:.1f}" y="{y(b)+dy:.1f}">{n}</text>' for n,a,b,dx,dy in lab)}{''.join(f'<text class="faint" x="{x(a):.1f}" y="{y(b):.1f}">{n}</text>' for n,a,b in faint)}</svg>'''
def finder():
    first=data.FINDER[0]
    return f'''<div class="finder"><div>{karnes_map()}</div><div><div class="f"><label for="finder-issue">What is the problem?</label><select id="finder-issue">{''.join(f'<option value="{i}">{E(x["issue"])}</option>' for i,x in enumerate(data.FINDER))}</select></div>
<div class="answer" id="finder-out" aria-live="polite"><h3>{E(first['who'])}</h3>{''.join(f'<p>{E(s)}</p>' for s in first['say'])}<p><a href="{first['link']}">{E(first['linkText'])}</a></p></div></div></div>'''
def home():
    rows=''.join(f'<tr data-until="{b}"><td>{E(c)}</td><td><a href="{u}"><strong>{E(d)}</strong></a><br>{E(e)}</td></tr>' for a,b,c,d,e,u in data.DATES)
    idx=''.join(f'<div><h3><a href="{f}">{n}</a></h3><p>{d}</p><ul>'+''.join(f'<li><a href="{p["slug"]}.html">{E(p["nav"])}</a></li>' for p in P if p['group']==k)+'</ul></div>' for k,f,n,t,d in data.GROUPS)
    def pq(s,i):
        q=next(q for q in BY[s]['qs'] if q['id']==i); return f'<li><a href="{s}.html#{i}">{inline(q["q"])}</a></li>'
    n=sum(len(p['qs']) for p in P)
    body=f'''<div class="wrap front"><div><h1>Your government has to show you its public records.</h1>
<p class="dek">This site explains your rights in Kenedy and Karnes County. Each answer links to the law behind it. You will also find {len(data.LETTERS)} letters you can fill in and send.</p>
<form class="bigsearch" role="search" data-search="questions.html" action="questions.html"><label class="vh" for="hq">Search every answer</label><input id="hq" type="text" placeholder="Try: water shutoff" autocomplete="off"><button>Search</button></form>
<p class="hint">You can search {n} questions and answers, or <a href="questions.html">see the full list</a>.</p></div>
<div class="sheet"><p class="cap">Texas Government Code, Section 552.221</p>
<p>(a) An officer for public information of a governmental body shall <span class="hl">promptly</span> produce public information for inspection, duplication, or both on application by any person to the officer. In this subsection, "promptly" means <span class="hl">as soon as possible under the circumstances, that is, within a reasonable time, without delay.</span></p>
<span class="note">They have to start on your request right away.</span>
<p>(d) If an officer for public information cannot produce public information for inspection or duplication within 10 business days after the date the information is requested under Subsection (a), the officer shall <span class="hl">certify that fact in writing</span> to the requestor and <span class="hl">set a date and hour</span> within a reasonable time when the information will be available for inspection or duplication.</p>
<span class="note" style="margin-bottom:.4em">If it will take more than ten business days, they owe you a letter with a date. <a href="public-records.html">Read the full guide</a></span></div></div>
<section class="band gray"><div class="wrap"><h2>What do you need?</h2><div class="index">{idx}</div></div></section>
<section class="band"><div class="wrap"><h2>Who handles this?</h2><p class="lede">Pick a problem from the list. We will tell you which office to call.</p>{finder()}</div></section>
<section class="band"><div class="wrap feature"><div><h2 class="sec-h">Dates that matter here</h2><p>Many of these deadlines come only once a year.</p><table class="dates">{rows}</table></div>
<div><h2 class="sec-h">Start with these</h2><ul style="list-style:none;padding:0">{''.join(pq(*x) for x in data.POPULAR)}</ul></div></div></section>
<section class="band gray"><div class="wrap feature"><div><h2 class="sec-h">Schools get about half of your property tax</h2><p>The appraisal district sets the value of your home. The governments below set the tax rates. Each one has to vote on its rate in a public meeting, and you can go.</p>{bars()}<p><a class="btn" href="property-taxes.html">See how to protest</a></p></div>
<div><h2 class="sec-h">A bad translation, 1901</h2><p>In June 1901, Sheriff W. T. Morris questioned Gregorio Cortez at a ranch west of Kenedy. The interpreter got the words wrong. In the shooting that followed, the sheriff was killed and Cortez's brother was hurt. Cortez went to prison and was pardoned in 1913.</p><p>Today you can ask for an interpreter in court and at many public offices.</p><p><a href="language-access.html">How to ask for an interpreter</a></p></div></div></section>
<section class="band"><div class="wrap feature"><div><h2 class="sec-h">Send us a tip</h2><p>You can send us a tip about local government. We check each tip against public records and ask the people involved for their side before we publish anything.</p><p class="row"><a class="btn" href="tip.html">Send a tip</a> <a class="btn line" href="investigate.html">Learn how to check it yourself</a></p></div>
<div><h2 class="sec-h">Nothing published yet</h2><p>We have not finished an investigation yet. When we do, you will be able to read the records and see how the people involved responded.</p><p><a href="about.html">Read our standards</a></p></div></div></section>'''
    page('index.html','Got Tea? Know your rights in Kenedy and Karnes County','Plain answers about public records, open meetings, taxes, city services and elections in Kenedy and Karnes County, with links to the law.',body,scripts=('data.js','finder.js'),pid='home')
def questions():
    s=''.join(f'<section class="qgroup"><div><h2><a href="{p["slug"]}.html">{E(p["nav"])}</a></h2></div><ul>'+''.join(f'<li><a href="{p["slug"]}.html#{q["id"]}">{inline(q["q"])}</a></li>' for q in p['qs'])+'</ul></section>' for p in P)
    page('questions.html','All questions','Search every question answered on Got Tea?',f'''<div class="head"><div class="wrap"><h1>Search every question we have answered.</h1><form class="bigsearch" role="search" data-search="questions.html" action="questions.html" style="margin-top:22px"><label class="vh" for="q">Search</label><input id="q" type="text" placeholder="Try: junk car, late records, ambulance bill" autocomplete="off"><button>Search</button></form><p class="hint">Use plain words. We cannot see what you search for.</p></div></div><div class="wrap" style="padding-top:26px;padding-bottom:60px"><p class="status" id="count" aria-live="polite">{sum(len(p['qs']) for p in P)} questions answered</p><div id="results"></div><div id="all-questions">{s}</div></div>''',pid='questions',scripts=('search-index.js','search.js'))
exec((HERE/'extra_pages.py').read_text(encoding='utf-8'))
def main():
    # Clears only what this script makes, so a .git folder or a CNAME file in the output is safe.
    # To add an investigation, put its .html file in reports/ here. Files made by hand in the output are removed.
    OUT.mkdir(parents=True,exist_ok=True)
    for f in OUT.glob('*.html'): f.unlink()
    if (OUT/'assets').exists(): shutil.rmtree(OUT/'assets')
    (OUT/'assets').mkdir()
    for f in (HERE/'static').iterdir():
        (shutil.copytree if f.is_dir() else shutil.copy)(f,OUT/'assets'/f.name)
    plain=lambda s: re.sub(r'\s+',' ',re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',s).replace('*','').replace('|',' ')).strip()
    idx=[dict(q=q['q'],a=plain(q['short']),b=plain(' '.join(re.sub(r'^[$!~\-] ','',l) for l in q['lines'] if 'taxbars' not in l)),c='; '.join(c['label'] for c in q['cites']),p=p['nav'],u=f"{p['slug']}.html#{q['id']}") for p in P for q in p['qs']]
    J=lambda o: json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    (OUT/'assets/search-index.js').write_text('window.GT_INDEX='+J(idx)+';',encoding='utf-8')
    (OUT/'assets/data.js').write_text('window.GT_FINDER='+J(data.FINDER)+';window.GT_LETTERS='+J(data.LETTERS)+';window.GT_PRESETS='+J(data.PRESETS)+';window.GT_RATES='+J([dict(name=n,rate=round(r,6),school=bool(s)) for n,r,s in data.RATES])+';',encoding='utf-8')
    for p in P: guide(p)
    for g in data.GROUPS: hub(g)
    home(); questions(); extras()
    for f in (HERE/'reports').glob('*.html'): shutil.copy(f,OUT/f.name)
    (OUT/'.nojekyll').write_text(''); shutil.copy(HERE/'gitignore.txt',OUT/'.gitignore'); shutil.copy(HERE/'README-site.md',OUT/'README.md')
    print(len(list(OUT.glob('*.html'))),'pages,',len(idx),'answers ->',OUT)
main()
