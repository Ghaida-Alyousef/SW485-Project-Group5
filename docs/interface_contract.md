# Phase 2 Interface Contract — Dashboard Integration

**Owner:** Part C, dashboard integration (Yumna)
**Applies to:** every file or function the Streamlit dashboard reads from another part of the project.

The dashboard runs one booking through four steps:

```
booking inputs ──► Random Forest prediction + confidence ──► K-Means segment ──► Gemini briefing
  (Scenario page)      (Phase 1 outputs)                       (Part A outputs)      (Part B prompts)
```

Each step depends only on the files listed below. If you change one of them, keep the same file name, column names and meaning, or tell the integration owner before merging. The dashboard checks most of these rules when it starts and stops with a clear message if a rule is broken. See `Dashboard/pipeline.py`.

## 1. Shared conventions

| Rule | Value |
| --- | --- |
| Record identifier | `row_id` = row number in `Dataset/customer_booking.csv` (0 … 49,999). Every per-booking file uses it. |
| Positive class | `booking_complete = 1` (completed) |
| Train/test split | The `data_split` column in `Dataset/preprocessed_data.csv`. Historical rates use **training rows only**. |
| Random seed | 42 |
| Decision threshold | `tuned_threshold` in `model1_run_info.json` (0.19) |
| Secrets | `GEMINI_API_KEY` comes from Streamlit secrets, the environment or a local `.env`. It is never committed. |

## 2. Phase 1: data and supervised model (already delivered)

| File | Required content | Used for |
| --- | --- | --- |
| `Dataset/customer_booking.csv` | Original 14 columns, unchanged | Readable values, scenario input options, historical rates |
| `Dataset/preprocessed_data.csv` | 23 feature columns in Phase 1 order + `booking_complete` + `data_split` | Retraining the Random Forest. The dashboard re-creates the encoders from the training rows and checks that they reproduce this file exactly. |
| `Supervised_Learning/evaluation_results/model1_run_info.json` | `best_params`, `random_state`, `tuned_threshold` | Retraining with the tuned settings. The fitted model is not stored, as decided in Phase 1. |
| `.../model1_predictions.csv` | `row_id`, `y_true`, `y_proba` | Checking the retrained model; "observed outcome of similar scores"; list of test bookings |
| `.../model1_feature_importance.csv` | `feature`, `permutation_importance_mean` | Top-5 global drivers in the prompt; Key Booking Drivers chart |
| `.../model1_metrics.csv` | `metric`, `test_tuned_threshold` | Model reliability line (ROC-AUC, precision, recall) |

## 3. Part A: unsupervised learning

| File | Required content | Used for |
| --- | --- | --- |
| `Unsupervised_Learning/clustered_data.csv` | `row_id`, the 23 feature columns as in `preprocessed_data.csv`, `cluster` (final K-Means label) | Segment filter and charts; K-Means centroids for assigning new scenarios |
| `Unsupervised_Learning/clustering_results/segment_profiles.csv` | `segment`, `name`, `bookings`, `share_pct`, `completion_rate`, `median_purchase_lead`, `median_length_of_stay`, `mean_passengers`, `extra_baggage_rate`, `preferred_seat_rate`, `meal_rate` | Segment card and the `segment_profile` prompt text |

**Clustering space.** Same 23 features, with `route` and `booking_origin` re-standardised over all 50,000 rows (Section 2 of `Unsupervised_Learning/Phase2_Unsupervised_Learning.ipynb`). A new booking is assigned to the nearest centroid, where each centroid is the mean of its cluster in that space. This reproduces the saved labels for 99.99% of bookings. If the final clustering changes, re-export both files. No other change is needed.

## 4. Part B: Generative AI

| File / function | Required content | Used for |
| --- | --- | --- |
| `Generative_AI/prompts/T1_structured_executive_briefing.json` | `system_instruction`, `user_template`, `placeholders` | Default dashboard briefing (recommended in the T1/T2 evaluation) |
| `Generative_AI/template2.py` → `build_template2(case) -> str` | Uses the same placeholders as T1 | Optional action-plan view (T2 v1.1, marked "review before use") |
| `Generative_AI/api_config_template.py` | `MODEL_NAME`, `GENERATION_SETTINGS`, `THINKING_LEVEL` | Same model and settings as the notebook tests |

**Placeholder schema (`case` dict).** Both templates receive exactly these string fields, built by `pipeline.build_case()` in the same format as `build_case()` in `Phase2_Generative_AI.ipynb`:

| Key | Example |
| --- | --- |
| `booking_profile` | Multi-line list: passengers, channel, trip type, lead time, stay, flight, origin, services |
| `completion_probability` | `"25.1%"` |
| `decision_threshold` | `"19%"` |
| `predicted_outcome` | `"Likely to be completed"` / `"Likely to be abandoned"` |
| `likelihood_tier` | `"Low (…)"` below 0.19, `"Moderate (…)"` below 0.40, `"High (…)"` otherwise |
| `baseline_rate` | Training completion rate, `"14.9%"` |
| `origin_context`, `route_context` | `"- Bookings from Vietnam: 28.4% completed (299 training bookings)"` |
| `top_model_drivers` | Numbered list of the top-5 global drivers with this booking's values |
| `segment_profile` | Sentence from `segment_profiles.csv`, same wording as the notebook |

A new template must accept this dict unchanged. For a T1-style template, save it as JSON with the same keys. For a T2-style template, expose a `build_<name>(case) -> str` function.

## 5. Visual analytics (dashboard pages)

The Executive Overview, Key Booking Drivers and Passenger Segmentation pages (`app.py`, `visual_analytics.py`, `cluster_visualization.py`, `data_loader.py`) read the files above. The Scenario Analysis page (`scenario_analysis.py`) calls the pipeline below.

## 6. Integration API (`Dashboard/pipeline.py`)

| Function | Input → output |
| --- | --- |
| `load_artifacts()` | Loads and checks all files above, retrains the Random Forest → `Artifacts` |
| `encode_booking(a, profile)` | Raw booking dict (14 input fields) → 1×23 feature frame |
| `predict(a, encoded)` | → `probability`, `predicted_outcome`, `likelihood_tier`, tree-agreement interval, observed rate of similar held-out scores |
| `assign_segment(a, encoded)` | → `segment`, `name`, runner-up segment, profile, prompt text |
| `build_case(a, profile, prediction, segment)` | → placeholder dict (Section 4) |
| `run_pipeline(a, profile)` | All of the above in order → `{booking_profile, prediction, segment, case}` |
| `generate_briefing(template_id, case, api_key)` | `"T1"` or `"T2"` → `{response, model, prompt, word_count, response_seconds}` |

The Gemini call is separate from `run_pipeline`, so the API is only called when the user clicks **Generate briefing**.
