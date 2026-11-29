"""Scenario analysis page: booking inputs -> prediction -> segment -> GenAI briefing."""

import streamlit as st

import pipeline as P

NUMERIC = [('num_passengers', 'Passengers', 1), ('purchase_lead', 'Purchase lead time (days)', 1),
           ('length_of_stay', 'Length of stay (days)', 1), ('flight_hour', 'Flight hour', 1),
           ('flight_duration', 'Flight duration (hours)', 0.01)]
CATEGORICAL = ['sales_channel', 'trip_type', 'flight_day', 'booking_origin', 'route']
SERVICES = [('wants_extra_baggage', 'Extra baggage'), ('wants_preferred_seat', 'Preferred seat'),
            ('wants_in_flight_meals', 'In-flight meals')]


def _load_profile(profile):
    for k, v in profile.items():
        st.session_state['scenario_' + k] = bool(v) if k.startswith('wants_') else v


def _inputs(raw):
    # Defaults go into session state first, so 'Load booking' can overwrite them.
    for col, _, step in NUMERIC:
        st.session_state.setdefault('scenario_' + col, (int if step == 1 else float)(raw[col].median()))
    for col in CATEGORICAL:
        st.session_state.setdefault('scenario_' + col, raw[col].mode()[0])
    for col, _ in SERVICES:
        st.session_state.setdefault('scenario_' + col, bool(raw[col].mode()[0]))

    profile = {}
    a, b, c = st.columns(3)
    for i, (col, title, step) in enumerate(NUMERIC):
        cast = int if step == 1 else float
        with [a, b, c][i % 3]:
            profile[col] = st.slider(title, cast(raw[col].min()), cast(raw[col].max()), step=step, key='scenario_' + col)
    for i, col in enumerate(CATEGORICAL):
        with [a, b, c][(i + len(NUMERIC)) % 3]:
            profile[col] = st.selectbox(col.replace('_', ' ').capitalize(), sorted(raw[col].dropna().unique().tolist()),
                                        key='scenario_' + col)
    for i, (col, title) in enumerate(SERVICES):
        with [a, b, c][i]:
            profile[col] = int(st.checkbox(title, key='scenario_' + col))
    return profile


def render_scenario(raw, artifacts):
    st.subheader('Scenario analysis')
    st.caption('Describe a booking and follow it through the full pipeline: Random Forest prediction with confidence, '
               'K-Means passenger segment, then a Gemini executive briefing grounded in both.')

    left, right = st.columns([2, 1])
    with left:
        test_ids = artifacts.test_predictions['row_id'].tolist()
        row_id = st.selectbox('Start from a held-out test booking (optional)', [None] + test_ids,
                              format_func=lambda x: 'Custom scenario' if x is None else f'Test booking #{x}',
                              key='scenario_start_row')
    with right:
        st.write('')
        load, reset = st.columns(2)
        if load.button('Load booking', width='stretch', disabled=row_id is None):
            _load_profile(P.profile_from_row(artifacts, row_id))
            st.session_state['scenario_loaded_row'] = row_id
            st.rerun()
        if reset.button('Reset', width='stretch'):
            for key in list(st.session_state):
                if key.startswith('scenario_') or key.startswith('briefing_'):
                    del st.session_state[key]
            st.rerun()

    with st.expander('1. Booking inputs', expanded=True):
        profile = _inputs(raw)

    result = P.run_pipeline(artifacts, profile)
    pred, seg = result['prediction'], result['segment']
    st.session_state['integration_payload'] = result

    st.markdown('#### 2. Prediction and confidence')
    k = st.columns(4)
    k[0].metric('Completion probability', f"{pred['probability']:.1%}",
                delta=f"{(pred['probability'] - artifacts.baseline_rate) * 100:+.1f} pts vs average ({artifacts.baseline_rate:.1%})",
                delta_color='off')
    k[1].metric('Decision threshold', f"{pred['threshold']:.0%}",
                help='Chosen in Phase 1 to maximise out-of-fold F1.')
    k[2].metric('Model decision', 'Complete' if pred['predicted_class'] else 'Abandon')
    k[3].metric('Likelihood tier', pred['likelihood_tier'].split(' (')[0])
    lo, hi = pred['tree_interval']
    obs = pred['observed_similar']
    st.markdown(
        f"- **Tree agreement:** {pred['tree_share_above_threshold']:.0%} of the 300 trees place this booking above the threshold; "
        f"the middle 80% of tree estimates fall between **{lo:.0%}** and **{hi:.0%}**.\n"
        + (f"- **Observed outcome of similar scores:** of {obs['n']:,} held-out test bookings scored within ±5 points, "
           f"**{obs['rate']:.1%}** were actually completed.\n" if obs['n'] else
           "- **Observed outcome of similar scores:** no held-out bookings received a similar score.\n")
        + f"- **Model reliability:** test ROC-AUC {artifacts.metrics['roc_auc']:.3f}; at this threshold, "
          f"{artifacts.metrics['precision']:.0%} of bookings flagged as completing did complete and "
          f"{artifacts.metrics['recall']:.0%} of completed bookings were flagged.")
    loaded = st.session_state.get('scenario_loaded_row')
    if loaded is not None and P.profile_from_row(artifacts, loaded) == profile:
        saved = artifacts.test_predictions.set_index('row_id').loc[loaded]
        st.caption(f"Test booking #{loaded}: the saved Phase 1 probability was {saved['y_proba']:.1%}; "
                   f"the actual outcome was {'completed' if saved['y_true'] else 'not completed'}.")

    st.markdown('#### 3. Passenger segment')
    s = seg['profile']
    st.markdown(f"**Segment {seg['segment']}: {seg['name']}**")
    c = st.columns(4)
    c[0].metric('Segment completion rate', f"{s['completion_rate']:.1%}")
    c[1].metric('Segment size', f"{int(s['bookings']):,}", delta=f"{s['share_pct']:.1f}% of bookings", delta_color='off')
    c[2].metric('Typical lead time', f"{s['median_purchase_lead']:.0f} days", help='Median for the segment')
    c[3].metric('Typical stay', f"{s['median_length_of_stay']:.0f} days", help='Median for the segment')
    if seg['distance_ratio'] > 0.9:
        st.caption(f"This booking lies almost as close to segment {seg['runner_up']} ({seg['runner_up_name']}), "
                   'so treat the segment as approximate.')
    st.caption('Assigned to the nearest K-Means centroid from the saved Phase 2 clustering. Completion was not used to form segments.')

    st.markdown('#### 4. Executive briefing (Generative AI)')
    template = st.radio('Template', ['T1', 'T2'], horizontal=True,
                        format_func={'T1': 'T1: Structured executive briefing (recommended)',
                                     'T2': 'T2 v1.1: Segment-aware action plan (review before use)'}.get)
    system, prompt = P.fill_template(template, result['case'])
    key = P.get_api_key(st.secrets if _has_secrets() else None)
    cache_key = f"briefing_{template}_{hash(prompt)}"
    if st.button('Generate briefing', type='primary', disabled=key is None):
        with st.spinner('Asking Gemini...'):
            try:
                st.session_state[cache_key] = P.generate_briefing(template, result['case'], key)
            except RuntimeError as error:
                st.error(str(error))
    if key is None:
        st.info('No GEMINI_API_KEY is configured, so live briefings are off. The prompt that would be sent is shown below.')
    briefing = st.session_state.get(cache_key)
    if briefing:
        with st.container(border=True):
            st.markdown(briefing['response'])
        st.caption(f"Generated by {briefing['model']} in {briefing['response_seconds']} s, {briefing['word_count']} words. "
                   'AI-generated text: model drivers are global associations, not causes for this booking. '
                   'Review before acting.')
    with st.expander('Prompt sent to Gemini'):
        if system:
            st.markdown('**System instruction**')
            st.code(system, language='text')
        st.markdown('**User prompt**')
        st.code(prompt, language='text')


def _has_secrets():
    try:
        return len(st.secrets) > 0
    except Exception:
        return False
