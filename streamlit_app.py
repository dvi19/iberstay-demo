from pathlib import Path
import json
import pandas as pd
import streamlit as st
from uuid import uuid4

CHANNELS=['Website','Booking.com','Expedia','Reception']

def simulate(rooms, customers, hotel, category, nights, channels):
    # All guests request the same nights. Every channel sees its own sales.
    local={c:rooms for c in channels}
    shared=[rooms]*nights
    rows=[]
    events=[]
    for i in range(customers):
        channel=channels[i%len(channels)]
        own=local[channel]>0
        if own:
            local[channel]-=1
        approved=all(shared)
        if approved:
            shared=[n-1 for n in shared]
            events.append(dict(request=i+1,channel=channel,remaining=min(shared)))
        rows.append({'Request':i+1,'Channel':channel,'Independent':'Accepted' if own else 'Declined',
                     'Shared model':'Accepted' if approved else 'Declined'})
    old=rooms*len(channels)-sum(local.values())
    displays=[]
    for c in channels:
        available=rooms
        for e in events:
            available=e['remaining']
        displays.append({'Display':c,'Available':available,'Events':len(events)})
    return dict(source='Python simulation only. No database or Kafka connection.',run=uuid4().hex,
                rooms=rooms,customers=customers,hotel=hotel,category=category,nights=nights,channels=channels,
                old=old,confirmed=len(events),remaining=min(shared),conflicts=max(0,old-rooms),
                rows=rows,events=events,delivery=dict(displays=displays))

ROOT=Path(__file__).resolve().parent
R=ROOT
st.set_page_config(page_title='IberStay | Reservation lab',page_icon='🏨',layout='wide')
def html(s):
    st.markdown(s,unsafe_allow_html=True)

html("""<style>
.block-container{max-width:1330px;padding-top:3.3rem;padding-bottom:3rem}
[data-testid="stSidebar"]{background:#edf3f0}
[data-testid="stSidebarUserContent"]{padding-top:1.75rem}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:.65rem}
[data-testid="stMetric"]{padding:12px 16px;border:1px solid #dfe7e3;border-radius:12px;background:white}
[data-testid="stMetricValue"]{font-size:clamp(20px,2.1vw,32px);font-weight:650}
[data-testid="stMetricLabel"] p{font-size:.87rem}
.brand{font-family:Georgia,serif;font-size:30px;color:#143a39;letter-spacing:-1px}
.brow,.eyebrow{font-size:11px;font-weight:750;letter-spacing:1.6px;color:#206861;text-transform:uppercase}
.mast{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.mast h1{font:normal clamp(27px,3vw,42px)/1.14 Georgia,serif;color:#133c3b;padding:0;letter-spacing:-1px}
.stamp{background:#e2f2eb;padding:7px 12px;border-radius:22px;font-size:13px;font-weight:650;color:#10584a}
.saved{background:#f5edd9;color:#70510d}
.desc{color:#465f60;font-size:15px;line-height:1.4;margin-top:5px}
.compare,.rowflow,.copies{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.box{padding:18px 22px;background:white;border:1px solid #dce5e1;border-radius:14px}
.box h3{font-size:21px;padding:0;line-height:1.35;letter-spacing:-.4px}
.score{display:flex;gap:13px;align-items:center;margin:15px 0}
.score b{font:normal 44px/1 Georgia,serif}
.score span{font-size:14px;line-height:1.35}
.teal{color:#076b5c}.rust{color:#ab3920}
.tickets{display:flex;gap:5px;margin:12px 0;flex-wrap:wrap}
.ticket{font-size:14px;font-weight:650;flex:1;min-width:28px;max-width:68px;padding:6px 0;border-radius:5px;background:#d7efe6;text-align:center;color:#0f5a4b}
.over{background:repeating-linear-gradient(130deg,#fbd7cc,#fbd7cc 6px,#ffe4da 6px,#ffe4da 12px);color:#922f1e}
.no{background:#eef1f3;color:#52636e}
.math{border-top:1px solid #e6ece9;padding-top:11px;font-size:15px}
.note{padding:16px 21px;background:#123d3c;color:white;border-radius:12px;line-height:1.5}
.note b{color:#a7f2d5}
.flow{display:flex;align-items:stretch;gap:10px;margin:12px 0}
.node{flex:1;border:1px solid #d3e2dd;background:white;border-radius:12px;padding:15px;font-size:15px;line-height:1.45}
.node strong{display:block;font-size:17px;margin:4px 0}
.arrow{align-self:center;color:#477873;font-size:23px}
.hub{background:#123d3c;color:white;border-color:#123d3c}
.hub .brow{color:#a7f2d5}
.copies{grid-template-columns:repeat(auto-fit,minmax(134px,1fr));gap:10px}
.copy{background:#e8f4ef;border:1px solid #cce5db;border-radius:12px;padding:14px;text-align:center}
.copy b{font-size:23px;display:block;margin:4px 0}
.copy small{font-size:13px;color:#255c53}
.micro{font-size:13px;color:#486063}
.ridge{display:flex;gap:8px;align-items:center;margin:8px 0}
.ridge span{min-width:110px;font-size:14px}.ridge i{height:13px;border-radius:3px;display:block;background:#158272}
@media(max-width:850px){.compare{grid-template-columns:1fr}.flow{flex-direction:column}.arrow{transform:rotate(90deg)}.box{padding:14px}}
</style>""")
hotels=pd.read_csv(ROOT/'hotels.csv').set_index('hotel')
labels={i:f'{r.city} · {r.country} · #{i:02}' for i,r in hotels.iterrows()}
with st.sidebar:
    st.markdown('<div class="brand">IberStay <i>Hotels</i></div><div class="eyebrow">Reservation lab</div>',unsafe_allow_html=True)
    st.caption('Choose settings and run the Python model, or view the saved database experiment.')
    preset=st.selectbox('Scenario',['Last room','Peak demand','Exact capacity','Spare capacity','Custom'])
    hotel=st.selectbox('Hotel',list(labels),format_func=labels.get)
    category=st.selectbox('Room category',['Standard','Superior','Suite'])
    capacity=int(hotels.loc[hotel,'rooms']*{'Standard':6,'Superior':3,'Suite':1}[category]//10)
    nr,nq={'Last room':(1,5),'Peak demand':(5,20),'Exact capacity':(10,10),
        'Spare capacity':(15,5),'Custom':(3,8)}[preset]
    rooms=st.slider('Available rooms',1,min(20,capacity),min(nr,capacity),key='r'+preset+str(capacity))
    customers=st.slider('Booking requests',1,20,nq,key='q'+preset)
    nights=st.slider('Nights per stay',1,7,1)
    channels=st.multiselect('Channels',CHANNELS,default=CHANNELS)
    run=st.button('Run simulation',type='primary',width='stretch',disabled=not channels)
    if not channels:st.warning('Choose at least one channel.')
    st.caption('Requests rotate across the selected channels. Test stays start 15 January 2027.')

params=dict(rooms=rooms,customers=customers,hotel=hotel,category=category,nights=nights,channels=channels)
state=st.session_state
restore=st.sidebar.button('Show saved experiment',width='stretch')
if 'result' not in state or restore:
    state.result=json.loads((R/'example.json').read_text())
    state.result['source']='Recorded local PostgreSQL and Kafka experiment'
    state.model=False
if run:
    state.result=simulate(**params)
    state.model=True
r=state.result
model=state.model
def metrics(pairs):
    for col,(label,value) in zip(st.columns(len(pairs)),pairs):col.metric(label,value)

def plural(n,word):
    return f"{n} {word}"+('' if n==1 else 's')
badge='Simulation' if model else 'Recorded test'
html(f"""<div class="mast"><h1>Can we confirm this booking?</h1>
<span class="stamp {'' if model else 'saved'}">{badge} &nbsp;·&nbsp; {r['run'][:8]}</span></div>""")
st.caption('Online simulation · Python processes requests in order and models channel updates. No live PostgreSQL or Kafka services.' if model else 'Saved experiment · Recorded on the original PostgreSQL and Kafka system. Select Run simulation to try your own scenario online.')
sim,feed,impact,overview,architecture=st.tabs(['Booking test','Kafka updates','Business impact','Hotel history','How it works'])
def summary():
    html(f"""<div class="brow">{labels[r['hotel']]} &nbsp; / &nbsp; {r['category']} &nbsp; / &nbsp; {plural(r['nights'],'night')}</div>
    <div class="desc"><b>{plural(r['customers'],'request')}</b> across {plural(len(r['channels']),'channel')} for the same <b>{plural(r['rooms'],'available room')}</b>.</div>""")
    if any(params[k]!=r[k] for k in params):
        st.info('The controls have changed. Press Run simulation to replace the result shown here.')
def panel(old):
    total=r['customers']
    accepted=r['old'] if old else r['confirmed']
    excess=max(0,accepted-r['rooms'])
    declined=total-accepted
    title='Current system' if old else 'Proposed system'
    subtitle='Each channel sells from its own copy of the room count.' if old else ('Every channel checks one simulated room count.' if model else 'Every channel checks the same PostgreSQL inventory.')
    color='rust' if excess else 'teal'
    blocks=''.join('<span class="ticket '+style+'">'+symbol+'</span>' for style,symbol in
        ([('','✓')]*(accepted-excess)+[('over','!')]*excess+[('no','–')]*declined))
    calc=f"{accepted} accepted − {r['rooms']} available = {excess} extra" if excess else f"{accepted} accepted · {r['rooms']-accepted} left to sell"
    return f"""<div class="box"><div class="brow {color}">{'Modelled baseline' if old else ('Shared inventory model' if model else 'Recorded database result')}</div>
    <h3>{title}</h3><div class="desc">{subtitle}</div>
    <div class="score"><b class="{color}">{excess}</b><span><strong>{'overbooking' if excess==1 else 'overbookings'}</strong><br>{accepted} accepted · {declined} declined</span></div>
    <div class="tickets">{blocks}</div><div class="math">{calc}</div></div>"""
def flow(items):
    return '<div class="flow">'+'<div class="arrow">→</div>'.join(
        f'<div class="node {style}"><div class="brow">{step}</div><strong>{name}</strong>{desc}</div>'
        for step,name,desc,style in items)+'</div>'
with sim:
    summary()
    html('<div class="compare">'+panel(True)+panel(False)+'</div>')
    html('<div class="micro">One block per request, grouped by outcome. &nbsp; <b class="teal">✓ Room available</b> &nbsp; <b class="rust">! Accepted beyond capacity</b> &nbsp; – Declined</div>')
    if r['conflicts']:
        sold=sum(any(x['Channel']==c and x['Independent']=='Accepted' for x in r['rows']) for c in r['channels'])
        explanation=f"{sold} channels accepted bookings before sharing their sales. Together they promised {plural(r['old'],'room')} when only {r['rooms']} could be sold."
        title=f"{plural(r['conflicts'],'overbooking')} avoided."
    else:
        title='Both systems stayed within capacity.'
        explanation='One channel can track its own sales.' if len(r['channels'])==1 else 'The channels accepted no more rooms than the hotel had available.'
    html(f'<div class="note"><b>{title}</b> {explanation} The shared system confirmed {r["confirmed"]}.</div>')
    st.subheader('Who got a room?')
    df=pd.DataFrame(r['rows']).rename(columns={'Independent':'Current system','PostgreSQL':'Proposed system','Booking':'Database ID'})
    if model:
        df=df.rename(columns={'Shared model':'Proposed system'})
    else:
        df['Database ID']=df['Database ID'].astype('Int64').astype('string').fillna('-')
    st.dataframe(df,hide_index=True,width='stretch')
    st.caption('The model uses request order and equal starting inventory each night. It creates no real bookings.' if model else 'In this recorded test, requests competed for a database lock. Only confirmed bookings received an ID.')
    with st.expander('Why can both systems give different answers?'):
        st.write('Each channel starts with the same count. During the simulated delay, it subtracts its own sales but cannot see the others. In the proposed system all channels ask one database to confirm the entire stay.')
        st.write('Only the recorded experiment used concurrent database transactions. No external website receives a booking.')
    st.download_button('Download simulation' if model else 'Download recorded run',json.dumps(r,indent=2),file_name='run-'+r['run'][:8]+'.json',mime='application/json')
with feed:
    summary()
    st.subheader('How does every channel learn what is left?')
    if model:
        st.caption('Illustration of the Kafka workflow. Switch to Show saved experiment for recorded message offsets.')
        html(flow([('01 / Decide','Shared model',f"{r['confirmed']} confirmed. {r['remaining']} left each night.",''),
                   ('02 / Share','Simulated updates',plural(len(r['events']),'update'),'hub'),
                   ('03 / Read','Channel displays','Each display applies the updates in order.','')]))
        st.dataframe(pd.DataFrame(r['delivery']['displays']),hide_index=True,width='stretch')
        with st.expander('Inspect simulated updates'):
            st.dataframe(pd.DataFrame(r['events']),hide_index=True,width='stretch')
    elif 'delivery' in r:
        d=r['delivery']
        count=len(d['displays'])
        copies=d['displays']
        html(flow([('01 / Decide','PostgreSQL',f"{r['confirmed']} confirmed. {r['remaining']} left each night.",''),
                   ('02 / Share','Apache Kafka',f"{plural(len(d['offsets']),'update')} recorded in order.",'hub'),
                   ('03 / Read','Channel displays',f"{count} readers replayed the same updates.",'')]))
        html('<div class="copies">'+''.join(f"""<div class="copy">{row['Display']}<b>{r['rooms']} → {row['Available']}</b>
            <small>Rooms before → after</small><br><small>✓ {row['Events']} read</small></div>""" for row in copies)+'</div>')
        html(f"""<div class="note"><b>{sum(x['Available']==r['remaining'] for x in copies)} of {count} displays match PostgreSQL.</b> The database prevents a double sale. Kafka shares the result so each channel can refresh its screen.</div>""")
        with st.expander('Inspect recorded Kafka messages'):
            metrics([('Events sent',len(d['offsets'])),('Channel readers',count),('Replay time',str(d['elapsed'])+' s')])
            ev=pd.DataFrame(r['events'])[['reservation','channel','remaining']].copy()
            ev.columns=['Booking ID','Booked through','Rooms left']
            ev['Kafka offset']=d['offsets']
            st.dataframe(ev,hide_index=True,width='stretch')
            st.caption(f"Topic {d['topic']} · Partition {d['partition']}. An offset is the position of a message. Match the booking ID to the Booking test table.")
            st.caption('Replay time includes local setup. It does not measure internet delay.')
    if not model: st.caption('The original local demo sent confirmed changes after the requests finish. The displays represent simulated channels, with one real Kafka reader per channel.')
with architecture:
    st.subheader('How the original local system works')
    st.write('All sales channels must ask IberStay for the final decision. This is the rule that makes the proposed system work.')
    html(flow([('01 / Streamlit','Choose a scenario','Set rooms, requests, channels and length of stay.',''),('02 / Python','Start together','One worker per customer opens a database connection. All wait for the same start signal.',''),('03 / PostgreSQL','Check every night','Lock the requested dates and read the latest room count.','hub')]))
    html('<div class="compare"><div class="box"><div class="brow rust">If any night is full or missing</div><h3>Decline the stay</h3><div class="desc">Keep every night unchanged. No confirmation message goes to Kafka.</div></div><div class="box"><div class="brow">If every night is available</div><h3>Confirm the stay</h3><div class="desc">Save the booking and subtract one room per night in the same transaction.</div></div></div>')
    html(flow([('04 / Python','Read saved bookings','Publish confirmed changes after the requests finish.',''),('05 / Kafka','Record updates','Keep changes in order for each test.','hub'),('06 / Channel readers','Refresh availability','Each reader checks the room count against PostgreSQL.','')]))
    st.info('Hotel history is separate. Python summarises synthetic CSV files with pandas. The original test used isolated records so its results never change historical occupancy.')
    st.caption('Try the last room with four channels and then with only one. Compare the number of excess confirmations and the updates each reader sees.')
with impact:
    summary()
    st.subheader('What would an excess booking cost?')
    cost=st.number_input('Assumed cost per displaced booking (€)',0,5000,150,25)
    metrics([('Excess bookings avoided',r['conflicts']),('Potential cost avoided',f"€{cost*r['conflicts']:,}")])
    html(f"""<div class="note"><b>{r['conflicts']} × €{cost:,} = €{cost*r['conflicts']:,}</b> in potential relocation costs avoided for this run. Change the cost above to test another assumption.</div>""")
    st.caption('This estimate assumes every excess booking requires relocation. It is not measured revenue or an annual forecast.')
    st.subheader('Saved PostgreSQL tests')
    tests=pd.read_csv(R/'trials.csv')
    view=tests.groupby(['rooms','requests','channels','nights'],sort=False).agg(Runs=('run','size'),Independent=('independent_excess','max'),PostgreSQL=('sql_excess','max')).reset_index()
    view.columns=['Rooms','Requests','Channels','Nights','Runs','Current excess','Proposed excess']
    st.dataframe(view,hide_index=True,width='stretch')
    st.caption('Maximum excess confirmations in each group of saved tests. These are selected scenarios, separate from the current run.')
    st.download_button('Download test results',tests.to_csv(index=False),'trials.csv','text/csv')
with overview:
    st.subheader('Hotel history · 2024–2025')
    st.caption('Synthetic data for Spain and Portugal. Historical filters are independent of the test settings.')
    a,b=st.columns([2,1])
    scope=a.selectbox('Property',[0]+list(labels),format_func=lambda i:labels.get(i,'All 35 hotels'))
    year=b.selectbox('Period',['Both years','2024','2025'])
    def subset(name):
        x=pd.read_csv(R/name)
        if scope:x=x[x.hotel==scope]
        if year!='Both years':x=x[x.month.str.startswith(year)]
        return x
    x=subset('bookings.csv')
    inv=subset('nights.csv')
    metrics([('Bookings',f'{x.bookings.sum():,}'),('Cancellation rate',f'{x.cancelled.sum()/x.bookings.sum():.1%}'),('Occupancy',f'{inv.occupied.sum()/inv.capacity.sum():.1%}'),('Stay revenue',f'€{x.cents.sum()/1e8:,.2f}M')])
    st.markdown('**Monthly occupancy (%)**')
    monthly=inv.groupby('month')[['occupied','capacity']].sum()
    st.line_chart((100*monthly.occupied/monthly.capacity).rename('Occupancy'),height=230,color='#12746C')
    breakdown=x.groupby('channel')[['bookings','cancelled','cents']].sum()
    breakdown['Cancellation rate']=(100*breakdown.cancelled/breakdown.bookings).map('{:.1f}%'.format)
    breakdown['Stay revenue']=breakdown.pop('cents').map(lambda v:f'€{v/100:,.0f}')
    st.markdown('**Share of requests by channel**')
    html(''.join(f'<div class="ridge"><span>{ch}</span><i style="width:{v/breakdown.bookings.sum()*65:.2f}%"></i><b>{v/breakdown.bookings.sum():.1%}</b></div>' for ch,v in breakdown.bookings.items()))
    st.dataframe(breakdown,width='stretch')
    st.caption('Occupancy uses nights stayed in the period. Bookings and total room revenue use arrival month. Cancelled bookings generate no revenue. Prices exclude any additional services.')


