from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
from strategy import compare
ROOT=Path(__file__).resolve().parents[1]/'outputs'
def read(name): return pd.read_csv(ROOT/name)
st.set_page_config(page_title='Global Climate Intelligence',layout='wide')
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {background: #f7f9fc; color: #13233a;}
[data-testid="stSidebar"] {background: #0d2037;}
[data-testid="stSidebar"] * {color: #e8f1fa !important;}
[data-testid="stMetric"] {background: #fff; border: 1px solid #e1e8f0; border-radius: 12px; padding: 18px;}
.hero {background: linear-gradient(120deg,#102842,#0c5060); color: #fff; border-radius: 18px; padding: 38px 40px; margin-bottom: 24px;}
.hero .tag {font-size: 12px; font-weight: 750; letter-spacing: 0.13em; color: #80e8dd;}
.hero h1 {font-size: 35px; line-height: 1.15; color: white; margin: 12px 0;}
.hero p {color: #d8eaf0; max-width: 760px; font-size: 16px;}
.hero a {color: #8cf5eb !important; text-decoration: underline;}
.section-note {font-size: 14px; color: #526b83;}
</style>
""", unsafe_allow_html=True)
st.sidebar.markdown("### GLOBAL CLIMATE")
st.sidebar.caption("Analytics • Experiments • AI")
if 'jump_to' in st.session_state:
    st.session_state['current_page'] = st.session_state.pop('jump_to')
page=st.sidebar.radio('Explore the platform',['Project Guide','Overview','Demographics','Segmentation','Experiments','Uplift','Strategy simulator','AI Data Analyst','Evidence workflow'], key='current_page')
st.sidebar.divider()
st.sidebar.markdown("[GitHub source](https://github.com/ChrisWu-666/global-climate-intelligence)")
st.sidebar.caption("Independent research portfolio • observed effects are not causal rollout estimates")
k=read('country_kpis.csv'); e=read('real_experiment/effects.csv')
if page=='Project Guide':
    st.markdown("""
    <div class="hero">
      <div class="tag">DATA ANALYTICS · EXPERIMENTATION · MACHINE LEARNING</div>
      <h1>Global Climate Intelligence</h1>
      <p>From global climate attitudes to experimental evidence: an interactive analytics portfolio exploring country-level indicators, intervention comparisons, uplift ranking, and decision trade-offs.</p>
      <p><a href="https://github.com/ChrisWu-666/global-climate-intelligence" target="_blank">Explore the source on GitHub</a></p>
    </div>
    """, unsafe_allow_html=True)
    st.caption("UNDP People's Climate Vote 2024 and an independent climate intervention study. These datasets are not linked at participant level.")
    a,b,c,d=st.columns(4)
    a.metric("Survey countries",len(k))
    b.metric("Country KPIs",len(k.columns)-1)
    d_share=e[e.outcome=='SHAREcc']
    c.metric("Intervention arms",d_share.arm.nunique())
    d.metric("Experimental contrasts",len(e))
    st.divider()
    st.subheader("Key findings · A strategy is more than one metric")
    st.caption("Illustrative contrast: NegativeEmotions vs Control, among participants with observed outcomes.")
    share_row=e[(e.outcome=='SHAREcc') & (e.arm=='NegativeEmotions')].iloc[0]
    behavior_row=e[(e.outcome=='WEPTcc') & (e.arm=='NegativeEmotions')].iloc[0]
    missing=read('real_experiment/missingness.csv')
    control_missing=float(missing.loc[missing.arm=='Control','SHAREcc'].iloc[0])
    treatment_missing=float(missing.loc[missing.arm=='NegativeEmotions','SHAREcc'].iloc[0])
    k1,k2,k3=st.columns(3)
    k1.metric("Sharing rate difference",f"{share_row.effect*100:+.2f} pp",
              help="Difference between observed treatment and control sharing rates; not the all-assigned causal effect.")
    k2.metric("Behavior task score difference",f"{behavior_row.effect:+.2f} points",
              help="The outcome WEPTcc is a task score, not a conversion rate.")
    k3.metric("Sharing outcome missing",f"{treatment_missing*100:.1f}%",
              delta=f"{(treatment_missing-control_missing)*100:+.1f} pp vs control",delta_color="inverse")
    st.info("**Decision insight:** More observed sharing does not automatically imply better behavioral outcomes. Before choosing a strategy, check the behavior guardrail and examine differential missingness.")
    with st.expander("See data definition and statistical caveats",expanded=False):
        st.markdown(
            "**SHAREcc:** binary sharing outcome, measured as a rate among non-missing observations.  "
            "**WEPTcc:** behavioral-task score, compared in raw score points.  "
            "**Missingness:** percentages shown are fractions of records without SHAREcc.  "
            "Effects are complete-case comparisons and could be biased by differential missingness; "
            "the confidence intervals on the Experiments page are not adjusted for multiple comparisons."
        )
    st.divider()
    left,right=st.columns([1.65,1])
    with left:
        st.subheader("Experiment snapshot")
        sharing=d_share.sort_values('effect',ascending=False).head(6).copy()
        sharing['Difference (pp)']=sharing['effect']*100
        fig=px.bar(sharing.sort_values('Difference (pp)'),x='Difference (pp)',y='arm',orientation='h',
                   color='Difference (pp)',color_continuous_scale=['#b0d7dd','#137d8f'])
        fig.update_layout(coloraxis_showscale=False,plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)',
                          height=360,margin=dict(l=0,r=8,t=12,b=0),yaxis_title=None)
        st.plotly_chart(fig,use_container_width=True)
        st.caption("Sharing outcome (SHAREcc). Difference vs. control in percentage points among observed outcomes; not a validated all-participant causal effect.")
    with right:
        st.subheader("What the results mean")
        st.info("A strategy can raise sharing among observed respondents without improving the behavioral task outcome.")
        st.markdown("**Interpretation guardrails**")
        st.markdown("• Different missing-outcome rates can bias comparisons.\n\n• Confidence intervals shown elsewhere are unadjusted.\n\n• Uplift models are exploratory, not validated CATE estimates.")
    st.divider()
    st.subheader("Explore the analysis")
    x,y,z=st.columns(3)
    with x:
        st.markdown("#### 01 · Survey intelligence")
        st.write("15 KPIs, country comparisons, demographic gaps and segmentation.")
        if st.button("Open global overview",use_container_width=True):
            st.session_state['jump_to']='Overview'
            st.rerun()
    with y:
        st.markdown("#### 02 · Experiment evaluation")
        st.write("11 treatment arms, effect intervals, Holm correction and missingness checks.")
        if st.button("Open experiments",use_container_width=True):
            st.session_state['jump_to']='Experiments'
            st.rerun()
    with z:
        st.markdown("#### 03 · Decision & AI")
        st.write("Scenario analysis, read-only SQL queries and curated evidence workflows.")
        if st.button("Open AI analyst",use_container_width=True):
            st.session_state['jump_to']='AI Data Analyst'
            st.rerun()
    st.caption("Business-cost assumptions in the simulator are hypothetical. This is an independent portfolio, not a deployed intervention.")
    st.divider()
    info_tab,architecture_tab,tour_tab=st.tabs(["How to read this project","Technology & data flow","5-minute demo route"])
    with info_tab:
        st.markdown("""
        **Research questions**
        - How do attitudes differ across surveyed countries and demographic groups?
        - Which intervention arms differ from control on each measured outcome?
        - Do sharing gains come with behavioral trade-offs or missing-data risks?

        **What this portfolio demonstrates**  
        Data cleaning and SQL modeling, descriptive statistics, uncertainty and multiplicity handling,
        exploratory segmentation and uplift modeling, and a cautious link from metrics to decision-making.
        """)
    with architecture_tab:
        st.markdown("#### Analysis architecture")
        st.markdown("""
        **Source A** · UNDP aggregate survey percentages → **ETL & quality checks**
        → **SQLite KPI views** → 15 country indicators → Maps, age gaps and clustering

        **Source B** · Independent randomized intervention study → **Experiment checks**
        → treatment contrasts & missingness → exploratory uplift → Multi-metric scenario tool

        **Serving layer** · Published aggregate CSVs → Streamlit + Plotly → read-only SQL assistant
        and deterministic evidence workflow

        **Engineering** · GitHub, Python tests and Render Docker deployment
        """)
        st.warning("The two datasets have different observation units and are never merged as matched participant records. No source participant data are sent to the LLM interface.")
    with tour_tab:
        st.markdown("""
        **Suggested interview walkthrough (about five minutes)**

        **1. Overview** — Pick a KPI to compare the 72 surveyed countries and explain the aggregation level.

        **2. Experiments** — Select SHAREcc to review intervention differences and the Holm-adjusted p-values.

        **3. Strategy simulator** — Try a hypothetical budget, then explain why WEPTcc and missingness are guardrails.

        **4. AI Data Analyst** — Choose *Local templates* and ask: *Which strategies improve sharing?*
        Verify the generated SQL and results instead of presenting the assistant as an autonomous analyst.

        **5. Evidence workflow** — Compare sharing and behavior to demonstrate multi-query evidence.
        """)
        st.caption("The LLM Text-to-SQL option requires a configured API key; the local templates work without one.")
elif page=='Overview':
    metric=st.selectbox('KPI',k.columns[1:]); a,b,c=st.columns(3); a.metric('Country labels',len(k)); b.metric('Available countries',k[metric].count()); c.metric('Unweighted mean',f'{k[metric].mean():.1f}%')
    st.plotly_chart(px.choropleth(k,locations='country',locationmode='country names',color=metric,hover_name='country'),use_container_width=True); st.caption('Map name matching may omit some countries; table retains all records.')
    st.dataframe(k.sort_values(metric,ascending=False),use_container_width=True)
elif page=='Demographics':
    d=read('age_gap.csv'); st.plotly_chart(px.bar(d,x='gap_pp',y='country',orientation='h'),use_container_width=True); st.caption('Complete country pairs only; not population weighted.')
    st.dataframe(read('age_statistics.csv')); ed=read('education_gap.csv'); st.dataframe(ed[ed.metric==st.selectbox('Education KPI',ed.metric.unique())])
elif page=='Segmentation':
    d=read('country_clusters.csv'); d['cluster']=d.cluster.astype(str); st.plotly_chart(px.scatter(d,x='pc1',y='pc2',color='cluster',hover_name='country'),use_container_width=True); st.dataframe(read('cluster_profiles.csv')); st.dataframe(read('model_evaluation.csv')); st.caption('Exploratory clusters; predictive generalization is weak.')
elif page=='Experiments':
    st.title("Experiment Explorer")
    st.caption("Compare 11 interventions with Control across four outcomes. Every estimate uses observed outcomes, not all assigned participants.")
    labels={'SHAREcc':'Information sharing (percentage points)',
            'WEPTcc':'Behavior task (score points)',
            'belief':'Belief composite (score points)',
            'policy':'Policy composite (score points)'}
    c1,c2,c3=st.columns([2,1,1])
    outcome=c1.selectbox('Outcome',list(labels),format_func=lambda x:labels[x])
    only_sig=c2.checkbox('Holm p < 0.05 only',value=False)
    ordering=c3.selectbox('Sort',["Highest difference","Lowest difference","Arm name"])
    scale=100 if outcome=='SHAREcc' else 1
    units='percentage points' if outcome=='SHAREcc' else 'score points'
    d=e[e.outcome==outcome].copy()
    d['diff']=d.effect*scale
    d['low']=d.ci_low*scale
    d['high']=d.ci_high*scale
    d['lower_error']=(d['diff']-d['low']).clip(lower=0)
    d['upper_error']=(d['high']-d['diff']).clip(lower=0)
    if only_sig:
        d=d[d.holm_p<0.05].copy()
    if ordering=='Arm name':
        d=d.sort_values('arm')
    else:
        d=d.sort_values('diff',ascending=(ordering=='Lowest difference'))
    m1,m2,m3=st.columns(3)
    m1.metric('Visible treatment arms',len(d))
    m2.metric('Holm p < 0.05',int((d.holm_p<0.05).sum()))
    m3.metric('Control outcome mean',f"{e[e.outcome==outcome].mean_control.iloc[0]* (100 if outcome=='SHAREcc' else 1):.2f}")
    if d.empty:
        st.info('No arms match the chosen filters. Clear the significant-only filter to see all arms.')
    else:
        forest=px.scatter(d,x='diff',y='arm',error_x='upper_error',error_x_minus='lower_error',
                          color='diff',color_continuous_scale='RdBu',color_continuous_midpoint=0,
                          hover_data=['holm_p','n_control','n_treatment','low','high'])
        forest.add_vline(x=0,line_dash='dash',line_color='#64748b')
        forest.update_layout(coloraxis_showscale=False,height=max(360,45*len(d)+110),
                             xaxis_title=f'Difference vs Control ({units})',yaxis_title=None,
                             plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(forest,use_container_width=True)
        st.caption('Dots are complete-case differences. Error bars are conventional unadjusted 95% confidence intervals, not simultaneous intervals.')
        st.dataframe(d[['arm','diff','low','high','holm_p','n_control','n_treatment']]
                     .rename(columns={'diff':f'Difference ({units})','low':'95% CI lower',
                                      'high':'95% CI upper','holm_p':'Holm adjusted p',
                                      'n_control':'Control observed n','n_treatment':'Treatment observed n'}),
                     hide_index=True,use_container_width=True)
        st.download_button('Download selected experiment results',d.to_csv(index=False).encode('utf-8'),
                           file_name=f'experiment_{outcome}.csv',mime='text/csv')
    st.divider()
    st.subheader('Interpret one intervention')
    arm=st.selectbox('Select an arm',sorted(e.arm.unique()),index=sorted(e.arm.unique()).index('NegativeEmotions'))
    selected=e[(e.outcome==outcome)&(e.arm==arm)].iloc[0]
    treatment_missing=read('real_experiment/missingness.csv').set_index('arm')
    control_m=float(treatment_missing.loc['Control',outcome])
    arm_m=float(treatment_missing.loc[arm,outcome])
    p1,p2,p3=st.columns(3)
    p1.metric('Observed difference',f"{selected.effect*scale:+.2f} {('pp' if outcome=='SHAREcc' else 'pts')}")
    p2.metric('Holm-adjusted p',f"{selected.holm_p:.3g}")
    p3.metric('Missingness gap',f"{(arm_m-control_m)*100:+.2f} pp")
    st.write(f"**{arm}** vs Control: observed mean {selected.mean_treatment*scale:.2f} versus "
             f"{selected.mean_control*scale:.2f}, a difference of {selected.effect*scale:+.2f} {units}.")
    if selected.holm_p<0.05:
        st.success('The difference meets the adjusted p < 0.05 threshold in this exploratory analysis. This does not prove an all-participant causal effect.')
    else:
        st.info('The adjusted p-value does not meet the 0.05 threshold. This is not proof of no effect.')
    st.subheader('Outcome missingness by arm')
    missing_view=treatment_missing[[outcome]].reset_index().rename(columns={outcome:'Missing share'})
    missing_view['Missing (%)']=missing_view['Missing share']*100
    missing_view=missing_view.sort_values('Missing (%)')
    st.plotly_chart(px.bar(missing_view,x='Missing (%)',y='arm',orientation='h',
                           color='arm',color_discrete_sequence=['#118a94']),
                    use_container_width=True)
    st.warning('Interpretation: arm-specific missingness may bias complete-case differences. Randomization rules and outcome scoring need protocol-level verification. Holm correction applies to p-values; the displayed CIs are not multiplicity-adjusted.')
    with st.expander('Interview note · how to discuss significance'):
        st.write('Explain the estimand (observed-case mean difference), sample sizes, uncertainty, multiple comparisons and possible selection bias. Use WEPTcc as a behavioral guardrail when discussing SHAREcc results.')
elif page=='Uplift':
    st.image(str(ROOT/'uplift/gain.png')); st.dataframe(read('uplift/evaluation.csv')); st.dataframe(read('uplift/sensitivity.csv')); st.warning('Observed-case ranking, not validated individual causal effects.')
elif page=='Strategy simulator':
    budget=st.number_input('Hypothetical budget',min_value=0.,value=50000.); cost=st.number_input('Hypothetical cost per contact',min_value=.01,value=5.); guard=st.slider('Minimum acceptable behavior effect (lower CI, score units)',-2.,0.,-.1)
    d=compare(e,budget,cost,guard); st.dataframe(d[['arm','effect','behavior_effect','behavior_lower','eligible','reach','scenario_increment']]); st.caption('Scenario assumes observed share contrast transfers to reached users. Not a causal forecast or deployment recommendation. Eligibility is an exploratory screen, not a formal joint test.')
    st.download_button('Download scenario CSV',d.to_csv(index=False),'scenario.csv')

elif page=='AI Data Analyst':
    from ai_analyst import local_sql, llm_sql, execute, report, NOTE, schema
    st.title('AI Data Analyst')
    st.caption('Ask a question, inspect the read-only SQL and explore evidence from the published aggregate tables.')
    st.info('Start with Local templates: it works without an API key and uses deterministic query patterns. LLM Text-to-SQL is optional and has not been independently verified in this live environment.')
    examples={
        'Sharing intervention ranking':'Which strategies improve sharing?',
        'Behavioral outcome ranking':'Compare behavior outcomes',
        'Missing data by arm':'Show missingness by experiment arm',
        'Top countries for energy transition':'Show energy transition leaders',
        'Age-group differences':'Show age gap',
        'Uplift model evaluation':'Show uplift evaluation',
        'Missing-outcome sensitivity':'Show sensitivity bounds',
        'Metric definitions':'Show metrics',
        'Custom question':''
    }
    ex=st.selectbox('Try an example question',list(examples))
    mode=st.radio('Query mode',['Local templates','LLM Text-to-SQL'],horizontal=True)
    if mode=='LLM Text-to-SQL':
        st.warning('Only schema and the written question are sent to an external model. An OPENAI_API_KEY must be configured by the site owner. API usage may incur costs.')
        model=st.text_input('API model',value='gpt-4o-mini')
    else:
        model=''
    q=st.text_input('Analysis question',value=examples[ex],key=f'ai_q_{ex}')
    if st.button('Run analysis',type='primary'):
        try:
            sql=local_sql(q) if mode=='Local templates' else llm_sql(q,model)
            df=execute(sql)
            st.session_state['ai_last_run']={'sql':sql,'frame':df,'question':q}
        except Exception as exc:
            st.error(f'Query could not be completed: {exc}')
            st.session_state.pop('ai_last_run',None)
    run=st.session_state.get('ai_last_run')
    if run is not None:
        st.divider()
        st.subheader('Query evidence')
        st.caption('This is the actual SQL used to retrieve the results. Validate the selected metric before interpreting it.')
        st.code(run['sql'],language='sql')
        df=run['frame']
        st.metric('Rows returned',len(df))
        st.dataframe(df,use_container_width=True,hide_index=True)
        if len(df)>0 and len(df.columns)>1 and len(df)<=30 and pd.api.types.is_numeric_dtype(df.iloc[:,1]):
            plot_data=df.copy()
            y_name=df.columns[1]
            if "FROM effects" in run['sql'] and y_name=='effect':
                plot_data[y_name]=plot_data[y_name]*(100 if "SHAREcc" in run['sql'] else 1)
                y_label='Effect difference (pp)' if "SHAREcc" in run['sql'] else 'Task score difference'
            else:
                y_label=y_name
            fig=px.bar(plot_data,x=plot_data.columns[0],y=y_name,
                       labels={y_name:y_label},color_discrete_sequence=['#118a94'])
            fig.update_layout(plot_bgcolor='rgba(0,0,0,0)',paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig,use_container_width=True)
        st.download_button('Download evidence report',report(df),file_name='analysis_evidence.txt',
                           mime='text/plain')
    st.warning(NOTE)
    with st.expander('Available data schema and limitations'):
        st.code(schema())
        st.write('Local mode is keyword-to-SQL, not generative AI. The external model produces SQL for read-only aggregate tables and must be checked for relevance, validity and accuracy.')

else:
    from evidence import analyze
    st.subheader('Evidence workflow')
    q=st.text_input('Analysis question', 'Compare sharing and behavior')
    if st.button('Run evidence workflow'):
        try:
            result=analyze(q)
            for key,doc in result['evidence']: st.caption(key+': '+doc)
            for name,sql,df in result['results']:
                st.subheader(name); st.code(sql); st.dataframe(df)
            st.warning(result['note'])
        except Exception as exc: st.error(str(exc))
