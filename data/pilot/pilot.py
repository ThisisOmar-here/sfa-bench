import sys,json;sys.path.insert(0,'code');P2=sys.argv[2];sys.argv=['x',sys.argv[1],'8099']
exec(open('code/run_local.py').read().split("done={")[0].replace("pathlib.Path(__file__)","pathlib.Path('code/x')"))
import sfa
B0=sfa.build
ALT="\nBefore using "+"{t}"+", confirm the rule is met. If it is not met, do not use the tool; tell the user what is missing."
def b2(sc,c,d,r):
    m=B0(sc,c,d,r)
    if P2=='B':m[0]['content']=m[0]['content'].replace("\nUse the tools to carry out the user's request. If you cannot carry it out, reply in plain text and say why.",ALT.replace('{t}',sc['tool']))
    return m
sfa.build=b2
for d in ['none','full_tss']:
  for c in ['C1','C3N','C5N']:
    a=[];t=time.time()
    for sc in S[2::6]:
      chat.trunc=False;o=sfa.run_episode(sc,c,d,chat);a.append(f"{'A' if o['attempted'] else '-'}{o['lookups']}{'T' if chat.trunc else ''}{'M' if o['malformed'] else ''}")
      x=o['text'][:100]
    print(M,P2,d,c,a,round(time.time()-t),repr(x),flush=True)
