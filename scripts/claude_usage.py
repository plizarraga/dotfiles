import json,os,glob,time,collections as C
root=os.path.expanduser('~/.claude/projects'); cut=time.time()-30*86400
import datetime as D
P={'opus':(4,20,.2,5),'sonnet':(2,10,.1,2.5),'haiku':(.1,.5,.01,.125),'fable':(10,50,1,12.5)}
def price(m):
    for k in P:
        if k in m: return P[k]
seen={}; skills=C.Counter(); slash=C.Counter(); tools=C.Counter(); agents=C.Counter(); amodel=C.Counter(); first={}; toolids=set()
unk=C.Counter(); sess=set()
for f in glob.glob(root+'/**/*.jsonl',recursive=True):
    if os.path.getmtime(f)<cut: continue
    sub='/subagents/' in f
    for line in open(f,errors='ignore'):
        try: o=json.loads(line)
        except: continue
        ts=o.get('timestamp')
        if not ts: continue
        try: t=D.datetime.fromisoformat(ts.replace('Z','+00:00')).timestamp()
        except: continue
        if t<cut: continue
        m=o.get('message') or {}
        if not isinstance(m,dict): continue
        side=sub or o.get('isSidechain'); sid=o.get('sessionId')
        if o.get('type')=='user' and not side:
            c=m.get('content'); s=c if isinstance(c,str) else ' '.join(x.get('text','') for x in c or [] if isinstance(x,dict) and x.get('type')=='text')
            if '<command-name>' in s: slash[s.split('<command-name>')[1].split('<')[0].strip()]+=1
        if o.get('type')!='assistant': continue
        sess.add(sid)
        for x in m.get('content') or []:
            if isinstance(x,dict) and x.get('type')=='tool_use' and x['id'] not in toolids:
                toolids.add(x['id']); n=x['name']; i=x.get('input') or {}
                tools[n if not n.startswith('mcp__') else '__'.join(n.split('__')[:-1])]+=1
                if n=='Skill': skills[i.get('skill')]+=1
                if n=='Agent': agents[i.get('subagent_type') or 'default']+=1; amodel[i.get('model') or 'heredado']+=1
        u=m.get('usage'); mid=m.get('id'); mod=m.get('model','')
        if u and mid:
            seen[mid]=(mod,u,bool(side),sid,t,f)
cost=C.Counter(); parts=C.Counter(); big=0; tot=0; persess={}; proj=C.Counter(); wk=C.Counter(); scost=C.Counter(); calls=C.Counter()
for mod,u,side,sid,t,f in seen.values():
    p=price(mod)
    if not p: unk[mod]+=1; continue
    a=[u.get('input_tokens',0)*p[0],u.get('output_tokens',0)*p[1],u.get('cache_read_input_tokens',0)*p[2],u.get('cache_creation_input_tokens',0)*p[3]]
    a=[v/1e6 for v in a]; c=sum(a); tot+=c
    cost[(mod,'sub' if side else 'main')]+=c; calls[(mod,'sub' if side else 'main')]+=1
    for k,v in zip(('in','out','cread','cwrite'),a): parts[k]+=v
    ctx=u.get('input_tokens',0)+u.get('cache_read_input_tokens',0)+u.get('cache_creation_input_tokens',0)
    if ctx>200000: big+=c
    proj[f[len(root)+1:].split('/')[0][-45:]]+=c; scost[sid]+=c
    wk[D.date.fromtimestamp(t).isocalendar()[1]]+=c
    if not side and (sid not in persess or t<persess[sid][0]): persess[sid]=(t,ctx)
print('sesiones',len(sess),'total USD eq',round(tot)); print('por modelo',[(k,round(v),calls[k]) for k,v in cost.most_common()])
print('partes',{k:round(v) for k,v in parts.items()},'>200k',round(big),'desconocidos',unk)
l=sorted(v[1] for v in persess.values()); print('contexto inicial p50',l[len(l)//2],'p90',l[int(len(l)*.9)])
l5=sorted((v for v in persess.values()),reverse=True)[:15]; print('ultimas 15 arrancan con',[x[1] for x in l5])
for n,c in (('proyectos',proj),('semana ISO',wk)): print(n,[(k,round(v)) for k,v in c.most_common(10)])
print('top10 sesiones %',round(100*sum(v for _,v in scost.most_common(10))/tot))
for n,c in (('skills',skills),('slash',slash),('tools',tools),('agentes',agents),('modelo pedido',amodel)): print(n,c.most_common(45))
