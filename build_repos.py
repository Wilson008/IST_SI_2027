import pandas as pd, sys
p=pd.read_csv(sys.argv[1]); e=pd.read_csv(sys.argv[2]); x=pd.read_csv(sys.argv[3])
SUPPORT={'maven','ant','eclipse-launcher','xtend','mwe2'}
e=e.merge(p,on='project_path',how='inner')
e['key']=e.full_name.str.lower()
g=e.groupby('key').agg(full_name=('full_name','first'),
    mg_paths=('project_path',lambda s:';'.join(sorted(set(s)))),
    types=('type',lambda s:set(s)))
g['tech_tags']=g.types.apply(lambda t:';'.join(sorted(t-SUPPORT)))
g['support_tags']=g.types.apply(lambda t:';'.join(sorted(t&SUPPORT)))
excluded=g[g.tech_tags=='']
g=g[g.tech_tags!=''].drop(columns='types')
print('MG raw',len(p),'with files',e.project_path.nunique(),'unique full_name',len(g)+len(excluded),'support-only excluded',len(excluded),'MG kept',len(g))
# map path->key for xtext matching
alias={}
for _,r in p.iterrows():
    alias[r.project_path.lower()]=r.full_name.lower(); alias[r.full_name.lower()]=r.full_name.lower()
x['k0']=(x.login+'/'+x.repo).str.lower()
x['key']=x.k0.map(alias).fillna(x.k0)
x=x[['key','login','repo','type']].rename(columns={'type':'xtext_emse_type'})
m=g.merge(x,on='key',how='outer',indicator=True)
m['source']=m._merge.map({'left_only':'modelgraph','right_only':'xtext_emse','both':'both'})
xo=m.source=='xtext_emse'
m.loc[xo,'full_name']=m.loc[xo,'login']+'/'+m.loc[xo,'repo']
m.loc[xo,'tech_tags']='xtext'
m['xtext_emse_path']=(m.login+'/'+m.repo).where(m.login.notna(),'')
m['owner']=m.full_name.str.split('/').str[0]; m['name']=m.full_name.str.split('/').str[1]
m['stage']=0
m['xtext_in_mg_but_no_core']=False
out=m[['full_name','owner','name','source','stage','tech_tags','support_tags','xtext_emse_type','mg_paths','xtext_emse_path']].fillna('').sort_values('full_name',key=lambda s:s.str.lower())
out.to_csv('repositories.csv',index=False)
excluded.reset_index()[['full_name','mg_paths','types']].to_csv('excluded_support_only.csv',index=False)
print(out.source.value_counts()); print('total',len(out),'dup',out.full_name.str.lower().duplicated().sum())
# xtext entries that matched MG but MG side excluded (support-only)?
print('xtext matched to excluded MG',x.key.isin(excluded.index).sum())
t=out.tech_tags.str.split(';').explode().value_counts(); print(t.to_string())
