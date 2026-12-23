"""Deterministic project atlas, rotating spotlight, and rolling milestones."""
from collections import Counter
from datetime import date
from svg import esc, line, rect, text, write_pair


CODES = {'TypeScript':'TS','JavaScript':'JS','Python':'PY','HTML':'HTML','CSS':'CSS','Rust':'RS',
         'Java':'JAVA','C#':'C#','Swift':'SW','Shell':'SH'}


def next_target(value, step):
    return (value // step + 1) * step


def spotlight(repos, as_of):
    candidates = sorted((r for r in repos if not r['archived']), key=lambda r: r['name'].casefold())
    return candidates[date.fromisoformat(as_of).toordinal() % len(candidates)] if candidates else None


def draw_atlas(repos, out):
    ordered = sorted(repos, key=lambda r: r['name'].casefold())
    totals = Counter()
    for repo in ordered:
        totals.update({k:v for k,v in repo['languages'].items() if v > 0})
    languages = sorted(totals, key=lambda k: (-totals[k], k))[:6]
    codes = [CODES.get(lang, lang[:4].upper()) for lang in languages]
    split = (len(ordered)+1)//2
    height = max(1,split)*20 + 104
    body = text(0,16,'PROJECT ATLAS',10,'muted') + text(620,16,'LANGUAGES PRESENT',10,'muted','end')
    for half, group in enumerate((ordered[:split], ordered[split:])):
        left = half*324
        for j,code in enumerate(codes if group else []):
            body += text(left+163+j*25,42,code,8,'muted','middle')
        for i,repo in enumerate(group):
            y = 64+i*20
            label = repo['name'] if len(repo['name']) <= 25 else repo['name'][:24]+'…'
            body += text(left,y,label,10)
            for j,lang in enumerate(languages):
                present = repo['languages'].get(lang,0) > 0
                body += rect(left+159+j*25,y-8,8,8,'ink' if present else 'soft')
    body += line(0,height-46,620,height-46)
    body += text(0,height-25,' · '.join(f'{c} {l}' for c,l in zip(codes,languages) if c != l.upper()),9,'muted')
    body += text(0,height-8,'Filled means present, not proficiency · full comparison below',9,'muted')
    if not ordered:
        body += text(0,62,'No public projects yet.',12,'muted')
    desc = 'Project language connections. '+ '; '.join(r['name']+': '+', '.join(k for k in languages if r['languages'].get(k,0)>0) for r in ordered)
    write_pair(out,'atlas','Project atlas',desc,height,body)
    return desc


def draw_milestones(days, repos, out):
    values = [(sum(d['count'] for d in days),100,'CONTRIBUTIONS'),
              (sum(d['count']>0 for d in days),25,'ACTIVE DAYS'),
              (len({k for r in repos for k,v in r['languages'].items() if v>0}),5,'LANGUAGES')]
    body = text(0,16,'NEXT CHECKPOINTS',10,'muted')
    descriptions=[]
    for i,(value,step,label) in enumerate(values):
        x=i*214
        target=next_target(value,step)
        body += text(x,55,value,30)+text(x,77,f'/ {target} {label}',9,'muted')
        body += rect(x,96,186,5,'soft')+rect(x,96,round(186*value/target,2),5)
        body += text(x,122,f'{target-value} to next checkpoint',9,'muted')
        descriptions.append(f'{label.lower()}: {value}, next checkpoint {target}')
    body += line(0,145,620,145)+text(0,166,'Activity: rolling 365 days · languages: current public code',9,'muted')
    desc='; '.join(descriptions)+'. Activity uses the rolling 365-day window; language count uses current public code. These are automatic numeric checkpoints, not GitHub awards.'
    write_pair(out,'milestones','Next checkpoints',desc,184,body)
    return desc


def comparison(repos):
    rows=[]
    for r in sorted(repos,key=lambda r:r['name'].casefold()):
        languages=' · '.join(k for k,v in sorted(r['languages'].items(),key=lambda item:(-item[1],item[0])) if v>0)
        status='Archived' if r['archived'] else 'Open'
        rows.append(f'<tr><td><a href="{esc(r["url"])}">{esc(r["name"])}</a></td><td>{esc(languages or "Unclassified")}</td><td>{esc(r["pushed"])}</td><td>{status}</td></tr>')
    return '<details>\n<summary><samp>COMPARE THE PROJECTS</samp></summary>\n<table>\n<tr><th>Project</th><th>Languages by code size</th><th>Last push · UTC</th><th>Status</th></tr>\n'+'\n'.join(rows)+'\n</table>\n</details>'


def discovery(data, describe):
    repo=spotlight(data['repositories'],data['as_of'])
    if not repo:
        return ''
    return ('<details>\n<summary><samp>THE FROG PICKED A PROJECT FOR YOU</samp></summary>\n'
            f'<p><b><a href="{esc(repo["url"])}">{esc(repo["name"])}</a></b></p>\n'
            f'<p>{esc(describe(repo))}</p>\n'
            f'<p><sub>A rotating daily spotlight · {esc(data["as_of"])} UTC</sub></p>\n</details>')
