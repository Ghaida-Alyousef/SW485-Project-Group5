import streamlit as st
import plotly.express as px
from data_loader import load_data, load_importance
import pipeline
from visual_analytics import style, rate_chart, label, BLUE, GRAY
from scenario_analysis import render_scenario
from cluster_visualization import render_clusters

st.set_page_config(page_title='CCO Flight Booking Advisory',page_icon='✈',layout='wide')
st.title('CCO Flight Booking Advisory')
st.caption('Executive decision support and visual analytics for booking completion')
try:
    raw, processed=load_data()
except (FileNotFoundError,ValueError,KeyError) as exc:
    st.error(f'Data validation failed: {exc}')
    st.stop()

@st.cache_resource(show_spinner='Retraining the Phase 1 Random Forest and loading segments (first visit only)...')
def load_artifacts():
    return pipeline.load_artifacts()

try:
    artifacts=load_artifacts()
except (FileNotFoundError,ValueError,KeyError) as exc:
    st.error(f'Model pipeline unavailable: {exc}')
    st.stop()

with st.sidebar:
    st.markdown('### Pages')
    page=st.radio('Navigate',['Executive Overview','Scenario Analysis','Key Booking Drivers','Passenger Segmentation'])
    st.divider()
    st.markdown('### Filters')
    if st.button('Reset filters',width='stretch'):
        for key in list(st.session_state):
            if key.startswith('filter_'): del st.session_state[key]
        st.rerun()
    filtered=raw.copy()
    for col,title in [('sales_channel','Sales channel'),('trip_type','Trip type'),('booking_origin','Booking origin'),('route','Route'),('flight_day','Flight day'),('cluster','Passenger segment')]:
        opts=sorted(raw[col].dropna().unique().tolist())
        selected=st.multiselect(title,opts,key='filter_'+col,format_func=(lambda x:f'Segment {x}') if col=='cluster' else str)
        if selected: filtered=filtered[filtered[col].isin(selected)]
    lo,hi=int(raw.purchase_lead.min()),int(raw.purchase_lead.max())
    lead=st.slider('Purchase lead time (days)',lo,hi,(lo,hi),key='filter_lead')
    filtered=filtered[filtered.purchase_lead.between(*lead)]
    st.caption(f'{len(filtered):,} of {len(raw):,} booking records')
    st.divider()
    with st.expander('Pipeline checks'):
        mc,sc=artifacts.model_check,artifacts.segment_check
        st.caption(f"Retrained Random Forest: test ROC-AUC {mc['roc_auc_retrained']:.3f} (Phase 1 saved: {mc['roc_auc_saved']:.3f}); "
                   f"same decision as Phase 1 for {mc['decision_agreement']:.1%} of {mc['test_rows']:,} test bookings.")
        st.caption(f"Segment assignment reproduces the saved K-Means labels for {sc['agreement']:.2%} of {sc['rows']:,} bookings.")
if page == 'Scenario Analysis':
    render_scenario(raw,artifacts)
elif filtered.empty:
    st.warning('No booking records match these filters. Adjust or reset the filters to continue.')
elif page == 'Executive Overview':
    st.subheader('Executive overview')
    st.caption('Historical booking records. The sidebar filters apply to every number and chart on this page.')
    n=len(filtered); completed=int(filtered.booking_complete.sum())
    a=st.columns(6)
    for c,title,value in zip(a,['Booking records','Completed','Completion rate','Incomplete','Incomplete rate','Segments'],[f'{n:,}',f'{completed:,}',f'{completed/n:.1%}',f'{n-completed:,}',f'{(n-completed)/n:.1%}',f'{filtered.cluster.nunique()}']): c.metric(title,value)
    st.caption(f'Average purchase lead time: {filtered.purchase_lead.mean():.1f} days')
    a,b=st.columns(2)
    with a:
        counts=filtered.booking_complete.value_counts().rename_axis('outcome').reset_index(name='records')
        counts['outcome']=counts.outcome.map({0:'Incomplete',1:'Completed'})
        fig=px.pie(counts,names='outcome',values='records',title='Booking completion distribution',color='outcome',color_discrete_map={'Completed':BLUE,'Incomplete':GRAY})
        st.plotly_chart(style(fig),width='stretch')
    with b: st.plotly_chart(rate_chart(filtered,'sales_channel','Completion by sales channel'),width='stretch')
    a,b=st.columns(2)
    with a: st.plotly_chart(rate_chart(filtered,'trip_type','Completion by trip type'),width='stretch')
    with b: st.plotly_chart(rate_chart(filtered,'purchase_lead','Completion by purchase lead time',True),width='stretch')
    st.plotly_chart(rate_chart(filtered,'booking_origin','Completion by booking origin (ten largest)'),width='stretch')
elif page == 'Key Booking Drivers':
    st.subheader('Key booking drivers')
    st.caption('Global model importance comes from the saved Random Forest evaluation and does not change with filters. Historical relationships below reflect the selected records; association does not establish causation.')
    try:
        imp=load_importance().sort_values('permutation_importance_mean').tail(15).copy()
        imp['name']=imp.feature.map(label)
        fig=px.bar(imp,x='permutation_importance_mean',y='name',orientation='h',title='Random Forest feature importance (held-out permutation)',labels={'permutation_importance_mean':'Mean decrease in ROC-AUC','name':'Feature'},color_discrete_sequence=[BLUE])
        st.plotly_chart(style(fig),width='stretch')
    except (FileNotFoundError,KeyError) as exc: st.warning(f'Model importance unavailable: {exc}')
    choices=['purchase_lead','sales_channel','trip_type','flight_duration','length_of_stay','wants_extra_baggage','wants_preferred_seat','wants_in_flight_meals']
    feature=st.selectbox('Explore observed booking behavior',choices,format_func=label)
    st.plotly_chart(rate_chart(filtered,feature,'Observed completion rate',feature in ['purchase_lead','flight_duration','length_of_stay']),width='stretch')
else:
    render_clusters(filtered,processed)
