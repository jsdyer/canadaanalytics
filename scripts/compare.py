"""Project a fixed Canadian report and DAP 2025 downloads. No credentials."""
import csv,json,sys,calendar
from pathlib import Path
D=Path(__file__).resolve().parents[1]
labels={'mobile':'mobile','desktop':'desktop','Windows':'Microsoft Windows','iOS':'Apple iOS','Macintosh':'Apple Macintosh','Android':'Google Android','Chrome OS':'Chrome OS','Linux':'GNU/Linux'}
channels=['Search Engines','Other Web Sites','Typed/Bookmarked','Social Networks']
def build(ca,us,agencies):
    rows=list(csv.reader(ca.open(encoding='utf-8-sig')))
    inds=[rows[0].index(f'2025/{m:02}/01') for m in range(1,13)]
    def series(name):
        return [int(next(r for r in rows if r[0]==name)[i]) for i in inds]
    visits=series('Visits')
    doc={'ca':{k:series(v) for k,v in labels.items()},'visits':visits,
         'sources':{a:sum(series(a)) for a in channels},'agencies':{}}
    for slug,title in agencies.items():
        def records(key):
            with (us/(slug+'_'+key+'.csv')).open(encoding='utf-8-sig') as f:
                return list(csv.reader(f))[1:]
        row={'title':title,'channels':{k:int(n) for k,n in records('top-session-channel-group')}}
        for key in ['devices','os']:
            series_map={a:[None]*12 for a in labels if (a in ('mobile','desktop'))==(key=='devices')}
            total=[0]*12
            for month,n,name in records(key):
                if not month.endswith(' 2025'):continue
                i=list(calendar.month_name).index(month.split()[0])-1
                total[i]+=int(n)
                if name in series_map:
                    if series_map[name][i]!=None: raise ValueError('Duplicate month and category')
                    series_map[name][i]=int(n)
            if not all(total): raise ValueError('Incomplete year for '+slug)
            row.update(series_map);row[key]=total
        doc['agencies'][slug]=row
    return doc
if __name__=='__main__':
    base=Path(sys.argv[1])
    data=build(base/'ca.csv',base/'us25',json.loads((D/'scripts/dap-sites.json').read_text()))
    (D/'web/study.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')

