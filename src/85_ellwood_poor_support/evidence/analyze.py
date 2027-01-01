import pandas as pd,numpy as np,statsmodels.api as sm
d=pd.read_csv('small.csv',na_values=' ')
d=d[d.VCF0009z>0]
rows=[]
for y,s in d.groupby('VCF0004'):
 if y<1972:continue
 a,w,p,t,j=[s['VCF'+k] for k in ['0886','0894','0223','0220','0809']]
 r={'year':y}
 def add(name,mask,**items):
  r[name]=sum(mask)
  if any(mask):
   for k,v in items.items():r[k]=np.average(v[mask],weights=s.VCF0009z[mask])
 b=a.between(1,3)&w.between(1,3)
 add('n',b,aid=100*(a==1),welfare=100*(w==1),aid_only=100*((a==1)&(w!=1)),welfare_only=100*((a!=1)&(w==1)),reverse=100*((a==3)&(w==1)),opposite=100*((a==1)&(w==3)))
 add('nt',p.between(0,97)&t.between(0,97),poor=p,recipients=t,warmer=100*(p>t),cooler=100*(p<t))
 add('nj',j.between(1,7),jobs=100*(j<=3),scale=8-j)
 add('nb',b&p.between(0,97)&t.between(0,97),bothdiff=100*((a==1)&(w!=1)&(p>t)))
 for key,condition in [("higher",p>t),("equal",p==t),("lower",p<t)]:
  mask=b&p.between(0,97)&t.between(0,97)&condition
  add("n_"+key,mask,**{key:100*((a==1).astype(int)-(w==1).astype(int))})
 rows.append(r)
z=pd.DataFrame(rows).set_index('year')
z['gap']=z.aid-z.welfare
z['warmgap']=z.poor-z.recipients
m=pd.read_csv('macro.csv',index_col=0)
m[['ul','gl']]=m[['u','g']].shift()
m[['u3','g3']]=m[['ul','gl']].rolling(3).mean()
z=z.join(m);z['trend']=z.index-2000
z.to_csv('anes_waves.csv')
print(z.iloc[:,:13].round(1).to_string(),z.iloc[:,:13].mean(),z[['n','nj','nt']].sum())
out=[]
for k in ['aid','welfare','gap','poor','recipients','warmgap','jobs','scale']:
 for suffix in ['','l','3']:
  cols=['u'+suffix,'g'+suffix,'trend']
  h=z[[k]+cols].dropna()
  f=sm.OLS(h[k],sm.add_constant(h[cols])).fit(cov_type='HC3',use_t=True)
  for i in cols[:2]:out.append([k,len(h),i,f.params[i],*f.conf_int().loc[i],f.pvalues[i]])
res=pd.DataFrame(out,columns='outcome n predictor beta low high p'.split());res.to_csv('anes_models.csv',index=False)
print(res.pivot(index='outcome',columns='predictor',values='beta').round(2))
