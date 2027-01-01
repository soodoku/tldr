import pandas as pd
a=pd.read_csv('anes.csv',usecols=['Version']+['VCF'+x for x in '0004 0009x 0009y 0009z 0010z 0011z 0220 0223 0886 0894 0809'.split()],low_memory=False)
print(a.Version.unique(),a.shape)
a.to_csv('small.csv',index=False)
