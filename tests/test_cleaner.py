import pandas as pd
from cleandatakit import DataCleaner

def test_cleaning():
    df = pd.DataFrame({'name':[' A ','A','B','C'],'age':[20,20,None,24]})
    c = DataCleaner(df).auto_clean()
    assert len(c.data)==3
    assert c.data.age.tolist()==[20,22,24]
    assert c.report['duplicates_removed']==1
    assert len(df)==4

def test_ranges():
    c = DataCleaner(pd.DataFrame({'age':[20,-50,24]})).auto_clean(invalid_ranges={'age':(0,120)})
    assert c.data.age.tolist()==[20,22,24]

def test_all_missing():
    c = DataCleaner(pd.DataFrame({'x':[None]})).auto_clean()
    assert c.report['remaining_missing']==1
