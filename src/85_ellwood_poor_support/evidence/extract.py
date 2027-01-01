# NORC https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip
import glob,pandas as pd,numpy as np
v=['natfare','natfarey']
d=pd.read_stata(glob.glob('GSS_stata/gss7224_r3a.dta')[0],columns=['year','wtssps']+v,convert_categoricals=False)
print(d.groupby('year')[v].count(),d[v].stack().value_counts(),d[v].dropna().shape)
out={}
for y,g in d.groupby('year'):
 row={}
 for k,x in zip(v,['w','a']):
  s=g[g[k].isin([1,2,3]) & (g.wtssps>0)]
  if len(s):
   row[x+'n']=len(s)
   for j,name in enumerate(['','right','much'],1):row[x+name]=100*np.average(s[k]==j,weights=s.wtssps)
   row[x+'raw']=100*(s[k]==1).mean()
 out[y]=row
pd.DataFrame(out).T.rename_axis('year').to_csv('gss.csv')
