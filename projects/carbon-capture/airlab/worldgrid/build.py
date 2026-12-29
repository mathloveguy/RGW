"""Offline grid screen. See README.md for boundaries, CC BY sources and field definitions."""
from calendar import monthrange
from collections import defaultdict, Counter
from sources import YEAR, read, write

FIELD = 'generation_kgco2e_mwh'
# Extra upstream methane per MWh of gas generation, relative to methane burned.
# HHV from 890.35 kJ/mol and 16.0425 g/mol. Multiplying the incremental gas
# by AR6 GWP100 does not rebase any of Ember's existing factors.
EXTRA_METHANE = .01 * 3600 / (.50 * (890.35/16.0425)) * 29.8

def numeric(row,key):
    return float(row[key]) if row[key] else None

def rounded(row):
    return {k:round(v,6) if isinstance(v,float) else v for k,v in row.items()}

def table():
    years = defaultdict(dict)
    losses = {r['code']:r for r in read('losses.csv')}
    for r in read('annual.csv'):
        if not r['code']:           # World is explicitly separate
            continue
        code,year = r['code'],int(r['year'])
        if year in years[code]:
            raise ValueError(f'repeated country/year {code}, {year}')
        years[code][year] = r
    output, scenarios = [], []
    for code, series in sorted(years.items()):
        year = max(series)
        row = series[year]
        i,g,d = (float(row[key]) for key in (FIELD,'generation_twh','demand_twh'))
        n = numeric(row,'net_imports_twh')
        if min(i,g,d)<=0 or len(code)!=3 or year>YEAR:
            raise ValueError(f'unsupported input at {code}')
        if n is not None and abs(d-g-n)>.003:
            raise ValueError(f'net trade mismatch at {code}')
        mt = float(row['emissions_mtco2e'])
        # Total emissions, generation and intensity are independently rounded.
        if abs(mt-i*g/1000) > .00051 + .00051*i/1000 + .00051*g/1000:
            raise ValueError(f'intensity mismatch at {code}')
        share = None if n is None else max(0., n)/d
        obs = losses.get(code)
        loss_year = int(obs['loss_year']) if obs else None
        loss = float(obs['loss_pct_output'])/100 if obs else None
        frac = loss*g/d if obs else None
        if obs and (loss_year>year or not 0<=frac<1):
            raise ValueError(f'inconsistent losses for {code}')
        flags=[]
        if code=='XKX': flags.append('user_code')
        if year<YEAR: flags.append('earlier_generation')
        if g<.1: flags.append('small_output')
        if share is None: flags.append('missing_trade')
        elif share>=.1: flags.append('import_sensitive')
        if not obs: flags.append('missing_loss')
        else:
            if loss_year!=year: flags.append('earlier_loss')
            if frac>.2: flags.append('high_loss')
        proxy = i/(1-frac) if obs else None
        output.append(rounded(dict(iso3=code,area=row['area'],year=year,
            generation_kgco2e_mwh=i,generation_twh=g,demand_twh=d,
            net_imports_twh=n,net_import_share_pct=None if share is None else 100*share,
            loss_year=loss_year,loss_pct_output=None if not obs else 100*loss,
            loss_pct_demand_proxy=None if not obs else 100*frac,
            td_proxy_kgco2e_mwh=proxy,common5_kgco2e_mwh=i/.95,flags='|'.join(flags))))
        gas = numeric(row,'gas_pct')
        delta = EXTRA_METHANE*gas/100 if gas is not None else None
        # Change just one assumption at a time on a shared 5% delivery basis.
        def blend(import_ci):
            return None if share is None else (i*(1-share)+import_ci*share)/.95
        history = [float(x[FIELD]) for x in series.values() if x[FIELD]]
        scenarios.append(rounded(dict(iso3=code,year=year,available_years=len(history),
            generation_min=min(history),generation_max=max(history),
            common5=i/.95,common10=i/.90,common15=i/.85,
            import25_at5=blend(25),import800_at5=blend(800),
            gas_generation_pct=gas,extra_ch4_generation=delta,
            extra_ch4_at5=None if delta is None else (i+delta)/.95,
            own_use1_at5=i/(.95-.01*g/d) if .01*g/d<.95 else None,
            own_use6_at5=i/(.95-.06*g/d) if .06*g/d<.95 else None)))
    return output,scenarios

def monthly_summaries(annual):
    monthly=defaultdict(dict)
    for r in read('monthly.csv'):
        yr,m = map(int,r['month'].split('-'))
        if yr!=YEAR or m in monthly[r['code']] or not 1<=m<=12:
            raise ValueError('unexpected monthly key')
        monthly[r['code']][m]=(float(r['generation_twh']),float(r[FIELD]))
    out=[]
    for code,rows in sorted(monthly.items()):
        if len(rows)!=12:
            continue
        pub=annual[code]
        if pub['year']!=YEAR:
            raise ValueError(f'annual vintage mismatch at {code}')
        generation=sum(g for g,_ in rows.values())
        mix=sum(g*z for g,z in rows.values())/generation
        hours={m:monthrange(YEAR,m)[1]*24 for m in rows}
        continuous=sum(hours[m]*rows[m][1] for m in rows)/sum(hours.values())
        lo=min(rows,key=lambda m:rows[m][1])
        hi=max(rows,key=lambda m:rows[m][1])
        out.append(rounded(dict(iso3=code,year=YEAR,
            annual_published=pub[FIELD],monthly_generation_weighted=mix,
            delta_vs_published=mix-pub[FIELD],relative_gap_pct=100*(mix/pub[FIELD]-1),
            check_gap_over_10pct=int(abs(mix/pub[FIELD]-1)>.10),
            flat_load_hour_weighted=continuous,
            min_month=lo,min_intensity=rows[lo][1],max_month=hi,max_intensity=rows[hi][1])))
    return out

def gb_windows():
    rows=read('gb.csv')
    slots={(r['month'],r['utc_hour']) for r in rows}
    assert len(slots)==len(rows)==288
    groups=defaultdict(list)
    for r in rows:
        yr,m=map(int,r['month'].split('-'))
        h=int(r['utc_hour'])
        count=int(r['half_hours'])
        if yr!=YEAR or not 0<=h<24 or count!=2*monthrange(YEAR,m)[1]:
            raise ValueError('incomplete GB actual series')
        val=float(r['actual_estimate_gco2_kwh'])
        for group in (r['month'],str(YEAR)):
            groups[group].append((h,count,val))
    result=[]
    for name,cells in sorted(groups.items()):
        item={'period':name,'half_hours':sum(n for _,n,_ in cells)}
        for a,b in ((0,24),(0,6),(6,12),(12,18),(18,24)):
            selected=[(n,k) for h,n,k in cells if a<=h<b]
            item[f'utc_{a:02d}_{b:02d}']=sum(n*k for n,k in selected)/sum(n for n,_ in selected)
        result.append(rounded(item))
    return result

def main():
    rows, scenarios=table()
    countries={r['iso3']:r for r in rows}
    seasonal=monthly_summaries(countries)
    gb=gb_windows()
    write('grid.csv',rows)
    write('sensitivity.csv',scenarios)
    write('seasonality.csv',seasonal)
    write('gb_windows.csv',gb)
    print('Country and economy codes',len(rows),dict(Counter(r['year'] for r in rows)))
    print('Loss observations',sum(bool(r['loss_year']) for r in rows))
    print('12-month series',len(seasonal),'GB half-hours',gb[0]['half_hours'])
    print('Monthly series with >10% discrepancy',sum(x['check_gap_over_10pct'] for x in seasonal))
    print('Extra methane stress per gas MWh',round(EXTRA_METHANE,4))

if __name__=='__main__':
    main()
