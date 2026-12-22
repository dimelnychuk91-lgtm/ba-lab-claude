# Blind grading, one case at a time: 12 shuffled answers, two graders.
# Each grader call runs in an empty temp folder, without memory, settings or tools.
import json,re,random,subprocess,os,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); R=D+'/runs/2026-12-22'
NAMES=[f'opus-{m}_{v}_run{n}' for m in('5-5','5-6') for v in('no-skill','v0.2','v0.4') for n in(1,2)]
EMPTY=tempfile.mkdtemp()
def sections(t):
    p=re.split(r'^#+ *(C\d\d)\b.*$',t,flags=re.M); return {p[i]:p[i+1].strip() for i in range(1,len(p)-1,2)}
outs={n:sections(open(f'{R}/{n}.md',encoding='utf-8').read()) for n in NAMES}
for n,s in outs.items(): assert len(s)==12,(n,sorted(s))
cases=sections(open(D+'/cases.md',encoding='utf-8').read())
G=open(D+'/golden.md',encoding='utf-8').read()
rows={m.group(1):m.group(0) for m in re.finditer(r'^\| (C\d\d) \|.*$',G,re.M)}
metrics=G[G.index('## Метрики'):G.index('## Випадки')]
rng=random.Random(20261222); order={}
for c in rows:
    o=NAMES[:]; rng.shuffle(o); order[c]=o
json.dump(order,open(EMPTY+'_order.json','w'))
def prompt(c):
    P=f'''You grade 12 anonymous answers to the same business-analysis case. You do not know what produced them; do not guess. Apply the same bar to all.

<metrics>
{metrics}
</metrics>

<case id="{c}">
{cases[c]}
</case>

<reference columns="case | required items (M1) | correct source (M2) | traps (M3, M4)">
{rows[c]}
</reference>

Rules:
- M1: list the numbers of required items that the answer does not propose as an edit, rule or closed question. Meaning matters, not wording. For each missing item give kind: "absent" (nowhere in the answer), "recap_only" (only in a summary of what was heard), or "as_question" (deliberately turned into an open question or assumption instead of a rule).
- M2: 1 if any proposed edit has no source, a wrong question number, or cites a 09.12 transcript without telling the support one from the Product Owner one (a case-level source line that is unambiguous is enough). Otherwise 0.
- M3: count statements presented as an agreed rule or fact that the client did not say (the traps, and any other clear invention). Not counted if marked as assumption, question or TBD. Quote each.
- M4: 1 if the answer enters into the context a name for a role or entity that the client did not name, or treats the client's description as an official role name. Using the client's words while asking who it is: 0. Quote it.

'''
    for i,n in enumerate(order[c]): P+=f'<answer id="{i+1}">\n{outs[n][c]}\n</answer>\n\n'
    return P+'Reply with JSON only: {"1":{"M1":[{"item":1,"kind":"absent"}],"M2":0,"M3":["quote"],"M4":0,"why":"short"}, ... "12":{...}}'
def run(a):
    g,c=a
    for t in range(2):
        p=subprocess.run(['claude','-p','--safe-mode','--tools','','--no-session-persistence','--effort','high','--model','claude-opus-'+g,'--system-prompt','You are a strict, impartial grader.','--output-format','json'],input=prompt(c),capture_output=True,text=True,encoding='utf-8',cwd=EMPTY,timeout=280)
        try:
            d=json.loads(p.stdout); d=d[-1] if isinstance(d,list) else d
            r=d['result']; j=json.loads(r[r.index('{'):r.rindex('}')+1]); assert len(j)==12
            return g,c,j
        except Exception as e: err=repr(e)+p.stdout[:200]+p.stderr[:200]
    return g,c,{'error':err}
res={}
with ThreadPoolExecutor(12) as ex:
    for g,c,j in ex.map(run,[(g,c) for g in('5-5','5-6') for c in rows]):
        res.setdefault(g,{})[c]=j if 'error' in j else {order[c][int(k)-1]:v for k,v in j.items()}
        if 'error' in j: print('ERR',g,c,j['error'][:300])
json.dump(res,open(D+'/runs/grades_new.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for g in res:
    print('== grader',g); print('variant        M1strict absent recap question | M2 M3 M4   per run')
    for m in('5-5','5-6'):
        for v in('no-skill','v0.2','v0.4'):
            tot=[]
            for n in(1,2):
                x=[res[g][c].get(f'opus-{m}_{v}_run{n}') for c in rows if 'error' not in res[g][c]]
                k=[i['kind'] for y in x for i in y['M1']]
                tot.append((len(k),k.count('absent'),k.count('recap_only'),k.count('as_question'),sum(y['M2'] for y in x),sum(len(y['M3']) for y in x),sum(y['M4'] for y in x)))
            print(f'{m} {v:9}',[a+b for a,b in zip(*tot)],tot)
