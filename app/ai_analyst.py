"""Read-only analytics assistant. No participant-level data sent to an LLM."""
import sqlite3, re, json, os
from pathlib import Path
import pandas as pd
from urllib.request import Request, urlopen
ROOT=Path(__file__).resolve().parents[1]/'outputs'
TABLES={'country_kpis':'country_kpis.csv','age_statistics':'age_statistics.csv','effects':'real_experiment/effects.csv','missingness':'real_experiment/missingness.csv','uplift':'uplift/evaluation.csv','metrics':'metric_dictionary.csv','sensitivity':'uplift/sensitivity.csv'}
NOTE='Survey KPIs are country aggregates, not population-weighted. Experiment contrasts use observed cases; differential missingness limits causal claims. SHAREcc is a proportion; WEPTcc is a task score. Confidence intervals are not multiplicity adjusted.'

def database():
    db=sqlite3.connect(':memory:')
    for name,path in TABLES.items(): pd.read_csv(ROOT/path).to_sql(name,db,index=False)
    db.execute('PRAGMA query_only=ON')
    db.set_authorizer(lambda action,a,b,c,d: sqlite3.SQLITE_OK if action in (sqlite3.SQLITE_SELECT,sqlite3.SQLITE_READ,sqlite3.SQLITE_FUNCTION) and (action!=sqlite3.SQLITE_FUNCTION or (b or '').lower() in {'avg','sum','min','max','count','round','abs','coalesce','lower','upper','total'}) else sqlite3.SQLITE_DENY)
    return db

def schema():
    return '\n'.join(f'{name}: '+', '.join(pd.read_csv(ROOT/path,nrows=0).columns) for name,path in TABLES.items())

def local_sql(q):
    q=q.lower()
    if '缺失' in q or 'missing' in q: return 'SELECT * FROM missingness'
    if 'uplift' in q or '增量模型' in q: return 'SELECT * FROM uplift'
    if '敏感性' in q or 'sensitivity' in q: return 'SELECT * FROM sensitivity'
    if '年龄' in q or 'age gap' in q: return 'SELECT * FROM age_statistics ORDER BY abs(mean_gap_pp) DESC'
    if '分享' in q or 'sharing' in q: return "SELECT arm, effect, ci_low, ci_high, holm_p FROM effects WHERE outcome='SHAREcc' ORDER BY effect DESC"
    if '行为' in q or 'behavior' in q: return "SELECT arm, effect, ci_low, ci_high, holm_p FROM effects WHERE outcome='WEPTcc' ORDER BY effect DESC"
    if '能源' in q or 'energy' in q: return 'SELECT country, rapid_transition FROM country_kpis WHERE rapid_transition IS NOT NULL ORDER BY rapid_transition DESC LIMIT 10'
    if '指标' in q or 'metric' in q: return 'SELECT * FROM metrics'
    raise ValueError('Unsupported local question. Try energy, age gap, sharing, behavior, missingness, uplift, sensitivity or metrics.')

def llm_sql(q,model):
    key=os.environ.get('OPENAI_API_KEY')
    if not key: raise ValueError('Set OPENAI_API_KEY in your environment.')
    payload={'model':model,'messages':[{'role':'system','content':'Return only one SQLite SELECT query, no markdown. Use only these aggregate tables and exact columns. Never invent data. If unsupported return SELECT NULL AS unsupported. '+NOTE+'\n'+schema()},{'role':'user','content':q} ]}
    req=Request('https://api.openai.com/v1/chat/completions',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    with urlopen(req,timeout=30) as r: return json.load(r)['choices'][0]['message']['content'].strip()

def execute(sql):
    sql=sql.strip().rstrip(';').strip()
    if not re.match(r'(?is)^select\b',sql) or ';' in sql or len(sql)>8000: raise ValueError('Only one SELECT statement is allowed.')
    db=database(); steps=[0]
    def limit():
        steps[0]+=1; return int(steps[0]>1000)
    db.set_progress_handler(limit,1000)
    try: return pd.read_sql_query('SELECT * FROM ('+sql+') LIMIT 200',db)
    finally: db.close()

def report(df):
    return f'Returned {len(df)} rows (maximum 200).\n\n'+df.to_csv(index=False)+'\n'+NOTE
