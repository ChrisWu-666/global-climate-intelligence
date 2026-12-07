"""Local lexical retrieval and bounded, deterministic multi-query workflow."""
from ai_analyst import execute, NOTE
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
DOCS = {
 'survey': '能源 energy rapid_transition country KPI: sum Very quickly and Somewhat quickly; country aggregates, unweighted; missing is not zero.',
 'experiment': '分享 sharing SHAREcc behavior WEPTcc 实验: observed-case treatment minus control; SHAREcc proportion, WEPTcc score; Holm adjusted p, unadjusted CI.',
 'missing': '缺失 missing sensitivity 敏感性: differential missingness limits causal interpretation; worst-case bounds are not confidence intervals.',
 'uplift': 'uplift 增量模型: T and S learner held-out observed-case gain area, not validated causal AUUC.',
 'age': '年龄 age gap: matched country 18–35 minus 60+ percentage points; not individual-level inference.'}
ROUTES = {
 'sharing': ('分享','sharing','share'), 'behavior': ('行为','behavior'), 'missing': ('缺失','missing'), 'sensitivity': ('敏感性','sensitivity'), 'uplift': ('uplift','增量模型'), 'energy': ('能源','energy'), 'age': ('年龄','age gap')}
SQL = {
 'sharing': "SELECT arm,effect,holm_p FROM effects WHERE outcome='SHAREcc' ORDER BY effect DESC",
 'behavior': "SELECT arm,effect,holm_p FROM effects WHERE outcome='WEPTcc' ORDER BY effect DESC",
 'missing': 'SELECT * FROM missingness', 'sensitivity':'SELECT * FROM sensitivity', 'uplift':'SELECT * FROM uplift',
 'energy':'SELECT country,rapid_transition FROM country_kpis ORDER BY rapid_transition DESC LIMIT 10', 'age':'SELECT * FROM age_statistics ORDER BY abs(mean_gap_pp) DESC'}
def retrieve(question,k=3):
    keys=list(DOCS); matrix=TfidfVectorizer(analyzer='char',ngram_range=(2,4)).fit_transform([*DOCS.values(),question]); scores=cosine_similarity(matrix[-1],matrix[:-1])[0]
    return [(keys[i],DOCS[keys[i]]) for i in sorted(range(len(keys)),key=lambda i:-scores[i])[:k] if scores[i]>0]
def analyze(question):
    q=question.lower(); routes=[r for r,terms in ROUTES.items() if any(t in q for t in terms)]
    if not routes: raise ValueError('Unsupported workflow question')
    if 'sharing' in routes:
        routes=list(dict.fromkeys(routes+['behavior','missing','sensitivity']))
    return {'evidence':retrieve(question), 'results':[(r,SQL[r],execute(SQL[r])) for r in routes], 'note':NOTE}
