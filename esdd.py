"""ESDD and impact due diligence engine.

Screens a company against the IFC Exclusion List, scores findings under
the eight IFC Performance Standards (2012), builds the ESAP, checks the
2X Criteria (February 2024) and computes IRIS+ 5.3c impact metrics.

Worked example: Sukriti Fibre Products Pvt Ltd, a fictional Indian maker
of moulded bagasse tableware. Every number is made up.

Run:  python esdd.py
"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'
RAW = DATA / 'raw'
OUT = HERE / 'outputs'

MIN_WAGE = {'Unskilled': 11021, 'Semi-skilled': 12123, 'Skilled': 13580}  # UP, 1 Oct 2025 to 31 Mar 2026
HOURS_LIMIT = 60          # assumption A3
NOC_KL_DAY = 150          # groundwater NOC
STACK_LIMIT = 150         # consent condition, mg/Nm3
ARREAR_MONTHS = 6         # assumption A4
HIGH, MEDIUM = 9, 4       # assumption A1
TWOX = {'ownership': 0.51, 'founders': 0.50, 'senior_mgmt': 0.30, 'board': 0.30, 'employment': 0.30}  # A6
SENIOR = 'Management'


def load():
    r = {p.stem: pd.read_csv(p) for p in RAW.glob('*.csv')}
    for n in ['drl_items', 'findings_register', 'esap', 'assumptions', 'scope_points']:
        r[n] = pd.read_csv(DATA / f'{n}.csv')
    return r


def rating(score):
    return 'High' if score >= HIGH else 'Medium' if score >= MEDIUM else 'Low'


def indicators(d):
    ro, hr = d['workforce_roster'], d['hours_register']
    facts = d['company_facts'].set_index('item')['value']
    I = {}
    I['workers'] = len(ro)
    I['contract_workers'] = int((ro.employer != 'Company').sum())
    I['contract_share'] = round(I['contract_workers'] / I['workers'], 4)
    I['women'] = int((ro.gender == 'F').sum())
    I['women_share'] = round(I['women'] / I['workers'], 4)
    below = ro[ro.wage < ro.skill.map(MIN_WAGE)]
    I['below_min_wage'] = len(below)
    I['wage_gap_month_rs'] = int((below.skill.map(MIN_WAGE) - below.wage).sum())
    I['wage_arrears_rs'] = I['wage_gap_month_rs'] * ARREAR_MONTHS
    I['under_18'] = int((ro.age < 18).sum())
    I['under_18_night'] = int(((ro.age < 18) & (ro['shift'] == 'Night')).sum())
    I['share_weeks_over_60'] = round((hr.hours > HOURS_LIMIT).mean(), 4)
    I['workers_over_60'] = int(hr[hr.hours > HOURS_LIMIT].worker_id.nunique())
    I['max_week_hours'] = int(hr.hours.max())
    inc = d['incident_register']
    lt = inc[inc['class'].isin(['Lost time', 'Serious'])]
    for fy, key in [('FY2024-25', 'fy25'), ('FY2025-26', 'fy26')]:
        n = int((lt.fy == fy).sum())
        I[f'lti_{key}'] = n
        I[f'ltifr_{key}'] = round(n / float(facts[f'manhours_{key}']) * 1e6, 2)
    I['serious_injuries'] = int((inc['class'] == 'Serious').sum())
    I['contract_share_of_lti_fy26'] = round((lt[(lt.fy == 'FY2025-26')].employer != 'Company').mean(), 4)
    ef, lim = d['effluent_monitoring'], d['consent_limits'].set_index('parameter')['limit']
    I['cod_exceed'] = int((ef.cod_mg_l > lim['cod_mg_l']).sum())
    I['bod_exceed'] = int((ef.bod_mg_l > lim['bod_mg_l']).sum())
    I['tss_exceed'] = int((ef.tss_mg_l > lim['tss_mg_l']).sum())
    I['ph_exceed'] = int(((ef.ph < lim['ph_min']) | (ef.ph > lim['ph_max'])).sum())
    I['effluent_exceed_months'] = int(((ef.cod_mg_l > lim['cod_mg_l']) | (ef.bod_mg_l > lim['bod_mg_l']) |
                                       (ef.tss_mg_l > lim['tss_mg_l'])).sum())
    I['cod_max'] = int(ef.cod_mg_l.max())
    w = d['water_meter'].copy()
    w['kl_day'] = w.withdrawal_kl / w.days
    I['water_kl'] = int(w.withdrawal_kl.sum())
    I['water_kl_day_avg'] = round(I['water_kl'] / w.days.sum(), 1)
    I['water_exceed_months'] = int((w.kl_day > NOC_KL_DAY).sum())
    I['water_over_noc_kl'] = int((w.withdrawal_kl - NOC_KL_DAY * w.days).clip(lower=0).sum())
    I['water_kl_per_m_pieces'] = round(I['water_kl'] / float(facts['production_m_pieces']), 1)
    st = d['stack_monitoring']
    I['stack_exceed_quarters'] = int((st.pm_mg_nm3 > STACK_LIMIT).sum())
    pm = d['permits_register']
    I['expired_consents'] = int((pm.permit.str.startswith('Consent') & pm.status.str.contains('pending')).sum())
    I['expired_fire_noc'] = int(((pm.permit_id == 'P05') & pm.status.str.startswith('Expired')).sum())
    I['expired_contractor_licences'] = int((pm.permit.str.startswith('Contract labour') & pm.status.str.startswith('Expired')).sum())
    I['expired_permits'] = int(pm.status.str.contains('Expired|pending').sum())
    g = d['grievance_log']
    I['grievances'] = len(g)
    I['open_grievances'] = int((g.status == 'Open').sum())
    I['community_grievances'] = int((g.source == 'Community').sum())
    I['forced_labour_signals'] = int(g.issue.str.contains('Identity documents|Forced to work').sum())
    I['posh_gaps'] = int(g.issue.str.contains('women').sum()) + 1   # +1: no external IC member (ESDD-2.08)
    ch = d['chemical_register']
    I['chem_gaps'] = int((ch.sds_available == 'No').sum() + (ch.bunded_storage == 'No').sum())
    I['pfas_agent_t'] = float(ch.loc[ch.pfas == 'Yes', 'annual_t'].sum())
    s = d['sales_by_market']
    I['revenue_cr'] = round(s.revenue_cr.sum(), 2)
    I['pfas_revenue_cr'] = round(s.loc[s.uses_pfas_agent == 'Yes', 'revenue_cr'].sum(), 2)
    I['eu_pfas_revenue_cr'] = round(s.loc[(s.uses_pfas_agent == 'Yes') & (s.market == 'EU'), 'revenue_cr'].sum(), 2)
    I['eu_revenue_cr'] = round(s.loc[s.market == 'EU', 'revenue_cr'].sum(), 2)
    I['export_share'] = round(s.loc[s.market != 'India', 'revenue_cr'].sum() / I['revenue_cr'], 4)
    I['eu_pfas_share_of_revenue'] = round(I['eu_pfas_revenue_cr'] / I['revenue_cr'], 4)
    sp = d['suppliers']
    I['suppliers_without_code'] = int((sp.code_of_conduct == 'No').sum())
    drl = d['drl_items']
    I['esms_docs_missing'] = int(drl.doc_id.isin(['ESDD-1.02', 'ESDD-1.04', 'ESDD-1.08']).sum() -
                                 (drl[drl.doc_id.isin(['ESDD-1.02', 'ESDD-1.04', 'ESDD-1.08'])].status == 'Received').sum())
    I['bagasse_claim_unsupported'] = 1   # ESDD-9.06: mills burned bagasse for their own power; claim not evidenced
    u = d['units_sold']
    I['pieces_m'] = round(u.m_pieces.sum(), 1)
    I['plastic_replaced_t'] = round((u.m_pieces * u.plastic_equiv_g_per_piece).sum(), 1)  # m pieces x g = t
    return I


def exclusion_screen(d):
    rows = [
        ('Production or trade illegal under host law or international conventions', 'No', 'Products are legal; PFAS agent is legal in India but restricted in EU food packaging (see F3.4)'),
        ('Weapons and munitions', 'No', 'Not involved'),
        ('Alcoholic beverages (excluding beer and wine)', 'No', 'Not involved'),
        ('Tobacco', 'No', 'Not involved'),
        ('Gambling, casinos and equivalent', 'No', 'Not involved'),
        ('Unbonded asbestos fibres', 'No', 'Not involved'),
        ('Drift net fishing longer than 2.5 km', 'No', 'Not involved'),
    ]
    return pd.DataFrame(rows, columns=['exclusion', 'involved', 'note'])


def findings(d, I):
    f = d['findings_register'].copy()
    f['value'] = f.indicator.map(I)
    f['triggered'] = f.value >= f.trigger_min
    f['score'] = f.severity * f.likelihood
    f['rating'] = f.score.map(rating)
    f['red_flag'] = f.triggered & (f.rating == 'High') & f.red_flag_category.notna()
    f.loc[~f.triggered, 'rating'] = 'Not triggered'
    return f


def esap(d, I, f):
    e = d['esap'].copy()
    e['cost_lakh'] = e.cost_lakh.replace('ARREARS', round(I['wage_arrears_rs'] / 1e5, 2)).astype(float)
    e = e.merge(f[['finding_id', 'rating', 'red_flag']], on='finding_id', how='left')
    return e


def twox(d, I):
    gv, ro = d['governance'], d['workforce_roster']
    sh = gv[gv.role == 'Shareholder']
    women_own = round(sh.loc[sh.gender == 'F', 'share'].sum(), 4)
    fo = gv[gv.role == 'Founder']
    women_found = round((fo.gender == 'F').mean(), 4)
    bd = gv[gv.role == 'Board']
    women_board = round((bd.gender == 'F').mean(), 4)
    sm = ro[ro.department == SENIOR]
    women_sm = round((sm.gender == 'F').mean(), 4)
    rows = [
        ('1A', 'Entrepreneurship: share of women ownership', women_own, TWOX['ownership']),
        ('1B', 'Entrepreneurship: business founded by a woman', women_found, TWOX['founders']),
        ('2A', 'Leadership: women in senior management', women_sm, TWOX['senior_mgmt']),
        ('2B', 'Leadership: women on the board', women_board, TWOX['board']),
        ('3', 'Employment: women in the workforce, plus a quality indicator', I['women_share'], TWOX['employment']),
    ]
    t = pd.DataFrame(rows, columns=['criterion', 'name', 'value', 'threshold'])
    t['met'] = t.value >= t.threshold
    t.loc[t.criterion == '3', 'met'] = False   # no quality indicator beyond legal compliance found
    t.loc[t.criterion == '3', 'note'] = 'Share is above the threshold, but no quality indicator beyond the law'
    extra = pd.DataFrame([
        ('4', 'Supply chain: commitment plus a quality indicator', None, None, False, 'No supply chain gender commitment'),
        ('5', 'Products and services for women and girls', None, None, False, 'Products are not designed for women'),
    ], columns=['criterion', 'name', 'value', 'threshold', 'met', 'note'])
    t = pd.concat([t, extra], ignore_index=True)
    basic_esg = False   # GBVH safeguarding gap (F2.6) and open red flags
    gov_acc = False     # no gender strategy, no gender data system
    aligned = bool(t.met.any() and basic_esg and gov_acc)
    return t, {'criteria_met': int(t.met.sum()), 'basic_2x_esg': basic_esg, 'governance_accountability': gov_acc,
               'aligned': aligned}


def impact(I):
    m = [
        ('PI3664', 'Volume of Plastic Removed (plastic replaced, t)', I['plastic_replaced_t'], 'Pieces sold x plastic weight per piece (A5)'),
        ('OI3160', 'Full-time Employees: Total', I['workers'], 'Roster, incl. contract workers'),
        ('OI6213', 'Full-time Employees: Female', I['women'], 'Roster'),
        ('OI8251', 'Full-time Employees: Managers', 7, 'Roster'),
        ('OI1571', 'Full-time Employees: Female Managers', 2, 'Roster'),
        ('OI0263', 'Water Withdrawn (kL)', I['water_kl'], 'Borewell meter'),
        ('OI4724', 'Workers Earning a Living Wage or Higher', None, 'Not measured: living wage benchmark not set'),
    ]
    dims = [
        ('What', 'Single-use plastic replaced by compostable fibre tableware', 3),
        ('Who', 'Food service buyers and waste systems in India, EU and US; 262 workers, 83 women', 2),
        ('How much', f"{I['plastic_replaced_t']:,.1f} t of plastic replaced a year (estimate)", 2),
        ('Contribution', 'Bagasse claim unsupported; plastic substitution likely but not unique', 1),
        ('Risk', 'PFAS use and compostability claims could undo the environmental case', 1),
    ]
    return (pd.DataFrame(m, columns=['iris_id', 'metric', 'value', 'source']),
            pd.DataFrame(dims, columns=['dimension', 'evidence', 'score_1_to_3']))


def run(write=True):
    d = load()
    I = indicators(d)
    f = findings(d, I)
    e = esap(d, I, f)
    x = exclusion_screen(d)
    t2, s2 = twox(d, I)
    im, dims = impact(I)
    trig = f[f.triggered]
    H = {
        'findings': len(trig),
        'high': int((trig.rating == 'High').sum()),
        'medium': int((trig.rating == 'Medium').sum()),
        'low': int((trig.rating == 'Low').sum()),
        'red_flags': int(f.red_flag.sum()),
        'esap_actions': len(e),
        'cp_actions': int((e.deadline == 'Before disbursement').sum()),
        'esap_cost_lakh': round(e.cost_lakh.sum(), 2),
        'cp_cost_lakh': round(e.loc[e.deadline == 'Before disbursement', 'cost_lakh'].sum(), 2),
        'exclusions_hit': int((x.involved == 'Yes').sum()),
        'ifc_category': 'B',
        'twox_criteria_met': s2['criteria_met'],
        'twox_aligned': s2['aligned'],
        'drl_items': len(d['drl_items']),
        'drl_received': int((d['drl_items'].status == 'Received').sum()),
    }
    by_ps = trig.groupby(['scope_id', 'rating']).size().unstack(fill_value=0)
    if write:
        OUT.mkdir(exist_ok=True)
        f.to_csv(OUT / 'findings.csv', index=False)
        e.to_csv(OUT / 'esap.csv', index=False)
        t2.to_csv(OUT / 'twox.csv', index=False)
        im.to_csv(OUT / 'impact_metrics.csv', index=False)
        pd.Series(I).to_csv(OUT / 'indicators.csv', header=['value'])
    return dict(d=d, I=I, findings=f, esap=e, exclusions=x, twox=t2, twox_summary=s2,
                impact=im, dims=dims, headline=H, by_ps=by_ps)


if __name__ == '__main__':
    R = run()
    for k, v in R['headline'].items():
        print(f'{k}: {v}')
    print(R['findings'][['finding_id', 'value', 'score', 'rating', 'red_flag']].to_string(index=False))
