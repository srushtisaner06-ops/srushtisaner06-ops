#!/usr/bin/env python3
"""Generate self-contained profile SVGs with real GitHub data. Standard library only."""
import argparse, collections, datetime as dt, html, json, os, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'assets' / 'generated'
BG='#101611'; PANEL='#19271b'; GOLD='#c6a263'; CREAM='#e8dcc0'; MUTED='#b2b9a4'; BORDER='#6b5e40'; GREEN='#80945c'

def esc(value): return html.escape(str(value), quote=True)
def text(x,y,value,size=16,color=CREAM,anchor='start',weight='normal',family='Georgia,serif'):
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{color}">{esc(value)}</text>'
def rect(x,y,w,h,fill,stroke='none',rx=8):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>'
def line(x1,y1,x2,y2,color=BORDER):
    return f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{color}"/>'
def write(name,w,h,body):
    OUT.mkdir(parents=True,exist_ok=True)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{esc(name.replace("-"," "))}</title>{rect(1,1,w-2,h-2,BG,BORDER,12)}{"".join(body)}</svg>\n'
    p=OUT/(name+'.svg'); tmp=p.with_suffix('.tmp'); tmp.write_text(svg,encoding='utf-8'); tmp.replace(p)

def request(url,token,body=None):
    headers={'User-Agent':'court-of-code-profile','Accept':'application/vnd.github+json','Authorization':'Bearer '+token}
    if body is not None: headers['Content-Type']='application/json'
    req=urllib.request.Request(url,headers=headers,data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(req,timeout=45) as response: return json.load(response)

def fetch(login,token):
    base='https://api.github.com'
    gql='''query($login:String!){user(login:$login){contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}'''
    result=request(base+'/graphql',token,{'query':gql,'variables':{'login':login}})
    if result.get('errors'): raise RuntimeError('GitHub GraphQL request failed: '+str(result['errors']))
    user=result['data']['user']; c=user['contributionsCollection']; cal=c['contributionCalendar']
    profile=request(f'{base}/users/{login}',token)
    repos=[]; page=1
    while True:
        rows=request(f'{base}/users/{login}/repos?type=owner&per_page=100&page={page}',token)
        repos.extend(row for row in rows if not row['fork'] and not row['private'])
        if len(rows)<100: break
        page+=1
    langs=collections.Counter(row['language'] for row in repos if row['language'])
    return {'contributions':cal['totalContributions'],'commits':c['totalCommitContributions'],'prs':c['totalPullRequestContributions'],'issues':c['totalIssueContributions'],'repos':profile['public_repos'],'stars':sum(row['stargazers_count'] for row in repos),'langs':langs,'weeks':cal['weeks'],'date':dt.datetime.now(dt.timezone.utc).date().isoformat()}

def render(d):
    pending=d is None; d=d or {}; stamp='Awaiting the first GitHub Actions sync' if pending else 'Updated '+d['date']+' UTC • GitHub public/accessible data'
    cards=[('Contributions','contributions'),('Commits','commits'),('Pull requests','prs'),('Issues opened','issues'),('Public repositories','repos'),('Stars earned on owned non-forks','stars')]
    b=[text(28,36,'CHRONICLES OF CONQUEST',23,GOLD),text(28,60,'Activity: past year • repository and star totals: current',15,MUTED)]
    for i,(label,key) in enumerate(cards):
        x=26+(i%3)*306;y=82+(i//3)*91
        b.extend([rect(x,y,296,80,PANEL,BORDER),text(x+15,y+25,label,14,MUTED),text(x+15,y+59,'—' if pending else f'{d[key]:,}',30,CREAM,weight='bold')])
    b.append(text(28,281,stamp,13,MUTED));write('chronicles',960,298,b)
    b=[text(28,38,'LANGUAGES OF THE COURT',23,GOLD),text(28,62,'Primary languages across owned, public, non-fork repositories',15,MUTED)]
    langs=d.get('langs',{}); total=sum(langs.values()); top=sorted(langs.items(),key=lambda p:(-p[1],p[0]))[:5]
    if not top:
        b.append(text(480,123,'Waiting for GitHub data' if pending else 'No language-tagged public repositories',17,MUTED,'middle'))
    else:
        for i,(name,n) in enumerate(top):
            y=82+i*34; b.extend([text(30,y+15,name[:30],15,CREAM),rect(265,y,510,19,'#2b3828',rx=4),rect(265,y,510*n/total,19,[GOLD,'#90a474','#b8a16f','#537b61','#8e645b'][i],rx=4),text(915,y+15,f'{n} repo'+('s' if n!=1 else '')+f' · {n/total:.0%}',15,CREAM,'end')])
    b.append(text(28,264,stamp,13,MUTED));write('languages',960,280,b)
    b=[text(28,38,'FOOTSTEPS THROUGH ELFHAME',23,GOLD),text(28,62,'Weekly contributions • past year',15,MUTED)]
    weeks=d.get('weeks',[]); values=[sum(day['contributionCount'] for day in week['contributionDays']) for week in weeks]
    x0,x1=62,922;y0,y1=94,237; maxval=max(values+[1]);
    for j in range(5):
        y=y1-(y1-y0)*j/4; b.extend([line(x0,y,x1,y,'#394230'),text(x0-9,y+4,'—' if pending else str(round(maxval*j/4)),12,MUTED,'end')])
    if values:
        pts=[(x0+(x1-x0)*i/max(1,len(values)-1),y1-(y1-y0)*v/maxval) for i,v in enumerate(values)]
        points=' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
        b.append(f'<polygon points="{x0},{y1} {points} {x1},{y1}" fill="#35482e" opacity=".9"/>')
        b.append(f'<polyline points="{points}" fill="none" stroke="{GOLD}" stroke-width="2.5" stroke-linejoin="round"/>')
        for i in sorted(set([0,len(weeks)//4,len(weeks)//2,3*len(weeks)//4,len(weeks)-1])):
            date=weeks[i]['contributionDays'][0]['date']; label=dt.date.fromisoformat(date).strftime('%b %y');b.append(text(pts[i][0],260,label,12,MUTED,'start' if i==0 else ('end' if i==len(weeks)-1 else 'middle')))
    else: b.append(text(480,170,'Awaiting actual contribution history',18,MUTED,'middle'))
    b.append(text(28,289,stamp,13,MUTED));write('activity',960,307,b)
    b=[text(28,38,'THE ROYAL TREASURY',23,GOLD),text(28,62,'Custom milestones • not official GitHub achievements',15,MUTED)]
    milestones=[('The First Blade','1 public repo','repos',1),('Court Builder','10 public repos','repos',10),('Golden Quiver','100 yearly contributions','contributions',100),('Oathkeeper','1 yearly pull request','prs',1)]
    for i,(name,goal,key,required) in enumerate(milestones):
        x=26+i*232; cx=x+106; y=81; earned=not pending and d[key]>=required
        accent=GOLD if earned else '#727e68'
        b.extend([rect(x,y,214,150,PANEL,BORDER),f'<path d="M{cx} {y+10}l23 10 5 25-15 23-26 0-15-23 5-25z" fill="#253529" stroke="{accent}" stroke-width="2"/>',f'<path d="M{cx-12} {y+46}l-3-13 8 5 7-11 7 11 8-5-3 13z" fill="{accent}"/>',line(cx-12,y+49,cx+12,y+49,accent),text(cx,y+87,name,18,CREAM,'middle'),text(cx,y+110,goal,12,MUTED,'middle'),text(cx,y+132,'AWAITING SYNC' if pending else ('EARNED' if earned else 'IN PROGRESS'),12,accent,'middle',weight='bold')])
    b.append(text(28,255,stamp,13,MUTED));write('treasury',960,271,b)

def placeholder_snake():
    b=[text(480,36,'THE SERPENT AWAITS',24,GOLD,'middle'),text(480,63,'Run the Royal Archive workflow to replace this artwork with your actual contribution snake.',15,MUTED,'middle')]
    for row in range(4):
        for col in range(48): b.append(rect(70+col*17,86+row*17,12,12,'#283526',rx=2))
    b.append('<path d="M80 140h68v-34h68v34h68v-34h68" fill="none" stroke="#c6a263" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"><animateTransform attributeName="transform" type="translate" values="0 0;450 0;0 0" dur="9s" repeatCount="indefinite"/></path>')
    b.append(text(480,173,'Decorative preview • not contribution data',13,MUTED,'middle'));write('serpent',960,190,b)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--preview',action='store_true');p.add_argument('--login',default=os.getenv('GITHUB_REPOSITORY_OWNER','srushtisaner06-ops'));args=p.parse_args()
    if args.preview: render(None); placeholder_snake()
    else:
        token=os.environ.get('GH_TOKEN')
        if not token: raise SystemExit('GH_TOKEN is required')
        render(fetch(args.login,token))
