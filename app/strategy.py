import pandas as pd

def compare(effects, budget, cost, guardrail):
    if budget < 0 or cost <= 0: raise ValueError('Invalid budget or cost')
    share=effects.query("outcome == 'SHAREcc'").copy()
    behavior=effects.query("outcome == 'WEPTcc'")[['arm','effect','ci_low']].rename(columns={'effect':'behavior_effect','ci_low':'behavior_lower'})
    result=share.merge(behavior,on='arm',validate='one_to_one')
    result['eligible']=(result.behavior_lower>=guardrail)&(result.holm_p<.05)&(result.ci_low>0)
    result['reach']=int(budget//cost)
    result['scenario_increment']=result.reach*result.effect
    return result.sort_values('effect',ascending=False)
