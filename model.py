"""Train locally on synthetic tickets. Test data is used only for reporting."""
from pathlib import Path
import re, json
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import f1_score

ROOT = Path(__file__).parent
DEFAULT = 0.50

def clean(s):
    s = re.sub(r'\S+@\S+|\b\d+\b', ' ', s.lower())
    return ' '.join(re.findall('[a-z]+', s))

def load(name):
    records = []
    for line in (ROOT/name).read_text().splitlines():
        team, phrases = line.split('|')
        records.extend((clean(t),team) for t in phrases.split(';') if clean(t))
    data = pd.DataFrame(records,columns=['text','team'])
    assert data.groupby('text').team.nunique().max()==1
    return data.drop_duplicates('text')

train = load('tickets.txt')
pipe = make_pipeline(TfidfVectorizer(token_pattern=r'[a-z]+'),LogisticRegression(C=5))
pipe.fit(train.text,train.team)

def route(text,threshold=DEFAULT):
    probs = pipe.predict_proba([clean(text)])[0]
    score = float(probs.max())
    suggestion = str(pipe.classes_[probs.argmax()])
    return dict(team=suggestion if score>=threshold else 'Review',suggestion=suggestion,score=score)

if __name__=='__main__':
    test=load('holdout.txt')
    assert set(train.text).isdisjoint(test.text)
    pred=pipe.predict(test.text)
    print('Train',len(train),'Test',len(test),'Macro F1',f1_score(test.team,pred,average='macro'))
    rows=[dict(text=x,actual=y,**route(x)) for x,y in test.values]
    for t in [.25,.4,.5,.6,.7]:
        sent=[r for r in rows if r['score']>=t]
        print(t,len(sent),'routed,',sum(r['suggestion']!=r['actual'] for r in sent),'wrong')
    print([r for r in rows if r['actual']!=r['suggestion']])
    vec,lr=pipe.steps[0][1],pipe.steps[1][1]
    model=dict(rows=rows,labels=lr.classes_.tolist(),bias=lr.intercept_.tolist(),
        terms={w:[vec.idf_[i],*lr.coef_[:,i]] for w,i in vec.vocabulary_.items()})
    (ROOT/'QueuePilot.html').write_text((ROOT/'dashboard.template').read_text().replace('MODEL_DATA',json.dumps(model)))
