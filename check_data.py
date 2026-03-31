import pandas as pd

train = pd.read_csv('process/results/train_selected.csv')
print('Shape:', train.shape)
print('\nTarget:')
print(train['TARGET'].value_counts())
print('\nImbalance ratio:', (train['TARGET']==0).sum() / (train['TARGET']==1).sum())
print('\nMissing % top 10:')
print((train.isnull().sum()/len(train)*100).sort_values(ascending=False).head(10))
print('\nFeatures count:', len([c for c in train.columns if c not in ['TARGET', 'SK_ID_CURR']]))




