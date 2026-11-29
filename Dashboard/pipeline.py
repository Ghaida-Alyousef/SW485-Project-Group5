"""Integration pipeline for the CCO dashboard (Part C, dashboard integration).

One booking goes through four steps, in this order:

    booking profile (user inputs)
      -> encode_booking()      same transformations as Phase 1 preprocessing
      -> predict()             Random Forest probability, decision and confidence
      -> assign_segment()      K-Means passenger segment (Phase 2 Part A)
      -> build_case()          prompt placeholders (Phase 2 Part B)
      -> generate_briefing()   Gemini briefing (Template 1 or Template 2 v1.1)

Everything is rebuilt from files that are already in the repository, so the
dashboard does not depend on a pickled model. The interface each team member
provides is described in docs/interface_contract.md.

This module has no Streamlit imports, so it can be tested and reused from a
notebook. app.py adds the Streamlit caching on top.
"""

from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(__file__).resolve().parent.parent
GENAI_DIR = ROOT / "Generative_AI"
EVAL_DIR = ROOT / "Supervised_Learning" / "evaluation_results"
CLUSTER_DIR = ROOT / "Unsupervised_Learning"

# ---------------------------------------------------------------------------
# Feature definitions (must match Phase 1 preprocessing in Phase1_Data_Exploration.ipynb)
# ---------------------------------------------------------------------------
SERVICE_COLUMNS = ["wants_extra_baggage", "wants_preferred_seat", "wants_in_flight_meals"]
SCALED_COLUMNS = ["num_passengers", "purchase_lead", "length_of_stay", "flight_hour",
                  "flight_duration", "total_extra_services"]
FREQUENCY_COLUMNS = ["route", "booking_origin"]
ONE_HOT_COLUMNS = ["sales_channel", "trip_type", "flight_day"]
INPUT_COLUMNS = ["num_passengers", "sales_channel", "trip_type", "purchase_lead", "length_of_stay",
                 "flight_hour", "flight_day", "route", "booking_origin", *SERVICE_COLUMNS,
                 "flight_duration"]

DAY_NAMES = {"Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday",
             "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday"}

# Likelihood tiers, identical to build_case() in Generative_AI/Phase2_Generative_AI.ipynb.
MODERATE_UPPER = 0.40


# ---------------------------------------------------------------------------
# Loaded artifacts
# ---------------------------------------------------------------------------
@dataclass
class Artifacts:
    raw: pd.DataFrame                 # original bookings, with data_split and cluster columns
    feature_columns: list[str]        # the 23 model features, in Phase 1 order
    train_mask: pd.Series
    scaling: dict                     # column -> (mean, std) fitted on training rows
    frequencies: dict                 # column -> {value: share of training rows}
    model: RandomForestClassifier
    run_info: dict
    threshold: float
    baseline_rate: float              # training completion rate
    test_predictions: pd.DataFrame    # saved Phase 1 predictions (row_id, y_true, y_proba)
    model_check: dict                 # retrained model vs. saved Phase 1 predictions
    cluster_scaling: dict             # route/booking_origin scaling used for clustering
    centroids: pd.DataFrame           # K-Means centroids in the clustering space
    segment_profiles: pd.DataFrame
    segment_check: dict               # nearest-centroid assignment vs. saved labels
    top_drivers: list[str]
    metrics: dict = field(default_factory=dict)


def load_data():
    """Raw bookings, preprocessed features and saved K-Means labels, aligned by row_id."""
    raw = pd.read_csv(ROOT / "Dataset" / "customer_booking.csv", encoding="latin-1")
    processed = pd.read_csv(ROOT / "Dataset" / "preprocessed_data.csv")
    clustered = pd.read_csv(CLUSTER_DIR / "clustered_data.csv", usecols=["row_id", "cluster"])
    clustered = clustered.set_index("row_id").sort_index()
    if len(raw) != len(processed) or not clustered.index.equals(pd.RangeIndex(len(raw))):
        raise ValueError("Dataset, preprocessed data and cluster labels do not cover the same rows.")
    raw = raw.copy()
    raw["data_split"] = processed["data_split"].to_numpy()
    raw["cluster"] = clustered["cluster"].to_numpy()
    return raw, processed


def fit_encoders(raw: pd.DataFrame, train_mask: pd.Series):
    """Re-create the Phase 1 encoders from the training rows only (no test leakage)."""
    train = raw.loc[train_mask].copy()
    train["total_extra_services"] = train[SERVICE_COLUMNS].sum(axis=1)
    scaling = {c: (float(train[c].mean()), float(train[c].std(ddof=0))) for c in SCALED_COLUMNS}
    frequencies = {c: train[c].value_counts(normalize=True).to_dict() for c in FREQUENCY_COLUMNS}
    return scaling, frequencies


def encode_frame(df: pd.DataFrame, scaling: dict, frequencies: dict, columns: list[str]) -> pd.DataFrame:
    """Encode raw bookings exactly like Dataset/preprocessed_data.csv."""
    out = df[INPUT_COLUMNS].copy()
    out["total_extra_services"] = out[SERVICE_COLUMNS].sum(axis=1)
    for c in FREQUENCY_COLUMNS:
        # Values never seen in training get frequency 0, as in Phase 1.
        out[c] = out[c].map(frequencies[c]).fillna(0.0)
    for c in SCALED_COLUMNS:
        mean, std = scaling[c]
        out[c] = (out[c] - mean) / std
    out = pd.get_dummies(out, columns=ONE_HOT_COLUMNS, dtype=float)
    return out.reindex(columns=columns, fill_value=0.0).astype(float)


def train_model(processed: pd.DataFrame, run_info: dict) -> RandomForestClassifier:
    """Retrain the Phase 1 Random Forest with its tuned hyperparameters.

    Phase 1 did not save the fitted model; it saved the tuned settings in
    model1_run_info.json. Refitting on the same training rows with the same
    seed takes well under a minute.
    """
    train = processed[processed["data_split"] == "train"]
    X = train.drop(columns=["booking_complete", "data_split"])
    model = RandomForestClassifier(**run_info["best_params"], random_state=run_info["random_state"], n_jobs=-1)
    model.fit(X, train["booking_complete"])
    return model


def load_artifacts() -> Artifacts:
    raw, processed = load_data()
    feature_columns = [c for c in processed.columns if c not in ("booking_complete", "data_split")]
    train_mask = processed["data_split"].eq("train")

    run_info = json.loads((EVAL_DIR / "model1_run_info.json").read_text())
    threshold = float(run_info["tuned_threshold"])
    scaling, frequencies = fit_encoders(raw, train_mask)

    # Check that the re-created encoders reproduce the saved preprocessed file.
    encoded = encode_frame(raw, scaling, frequencies, feature_columns)
    if not np.allclose(encoded.to_numpy(), processed[feature_columns].to_numpy(float), rtol=1e-6, atol=1e-7):
        raise ValueError("The re-created encoders do not reproduce Dataset/preprocessed_data.csv.")

    model = train_model(processed, run_info)

    # Compare the retrained model with the saved Phase 1 test predictions.
    saved = pd.read_csv(EVAL_DIR / "model1_predictions.csv")
    new_proba = model.predict_proba(processed.loc[saved["row_id"], feature_columns])[:, 1]
    from sklearn.metrics import roc_auc_score
    model_check = {
        "test_rows": int(len(saved)),
        "max_abs_difference": float(np.abs(new_proba - saved["y_proba"]).max()),
        "mean_abs_difference": float(np.abs(new_proba - saved["y_proba"]).mean()),
        "decision_agreement": float(((new_proba >= threshold) == (saved["y_proba"] >= threshold)).mean()),
        "roc_auc_saved": float(roc_auc_score(saved["y_true"], saved["y_proba"])),
        "roc_auc_retrained": float(roc_auc_score(saved["y_true"], new_proba)),
    }

    # K-Means centroids. The clustering notebook standardised route and booking_origin
    # over all 50,000 rows before clustering; the other 21 columns are used as they are.
    cluster_scaling = {c: (float(processed[c].mean()), float(processed[c].std(ddof=0))) for c in FREQUENCY_COLUMNS}
    cluster_space = to_cluster_space(processed[feature_columns], cluster_scaling)
    centroids = cluster_space.groupby(raw["cluster"].to_numpy()).mean()
    assigned = nearest_centroid(cluster_space.to_numpy(), centroids)
    segment_check = {"rows": int(len(raw)), "agreement": float((assigned == raw["cluster"].to_numpy()).mean())}
    segment_profiles = pd.read_csv(CLUSTER_DIR / "clustering_results" / "segment_profiles.csv").set_index("segment")

    importance = pd.read_csv(EVAL_DIR / "model1_feature_importance.csv")
    metrics = pd.read_csv(EVAL_DIR / "model1_metrics.csv")

    return Artifacts(
        raw=raw, feature_columns=feature_columns, train_mask=train_mask, scaling=scaling,
        frequencies=frequencies, model=model, run_info=run_info, threshold=threshold,
        baseline_rate=float(raw.loc[train_mask, "booking_complete"].mean()),
        test_predictions=saved, model_check=model_check, cluster_scaling=cluster_scaling,
        centroids=centroids, segment_profiles=segment_profiles, segment_check=segment_check,
        top_drivers=top_drivers(importance), metrics=_metrics_dict(metrics),
    )


def _metrics_dict(metrics: pd.DataFrame) -> dict:
    """Test-set metrics at the tuned threshold, keyed by metric name."""
    return metrics.set_index("metric")["test_tuned_threshold"].astype(float).to_dict()


# ---------------------------------------------------------------------------
# Step 1: encode one booking
# ---------------------------------------------------------------------------
def encode_booking(a: Artifacts, profile: dict) -> pd.DataFrame:
    missing = [c for c in INPUT_COLUMNS if c not in profile]
    if missing:
        raise KeyError(f"Booking profile is missing: {', '.join(missing)}")
    row = pd.DataFrame([{c: profile[c] for c in INPUT_COLUMNS}])
    for c in SERVICE_COLUMNS:
        row[c] = row[c].astype(int)
    return encode_frame(row, a.scaling, a.frequencies, a.feature_columns)


# ---------------------------------------------------------------------------
# Step 2: prediction with confidence
# ---------------------------------------------------------------------------
def likelihood_tier(p: float, threshold: float) -> str:
    if p < threshold:
        return "Low (below the decision threshold; the booking is expected to be abandoned)"
    if p < MODERATE_UPPER:
        return "Moderate (above the threshold, but the outcome is uncertain)"
    return "High (well above the average completion rate)"


def predict(a: Artifacts, encoded: pd.DataFrame) -> dict:
    """Probability, decision and three kinds of confidence information.

    - tree agreement: spread of the 300 individual tree estimates (model uncertainty)
    - observed rate: how often held-out bookings with a similar score actually completed
    - margin: distance from the 0.19 decision threshold
    """
    p = float(a.model.predict_proba(encoded)[0, 1])
    trees = np.array([t.predict_proba(encoded.to_numpy())[0, 1] for t in a.model.estimators_])
    low, high = np.percentile(trees, [10, 90])
    votes_above = float((trees >= a.threshold).mean())

    saved = a.test_predictions
    band = saved[(saved["y_proba"] - p).abs() <= 0.05]
    observed = {"rate": float(band["y_true"].mean()) if len(band) else None, "n": int(len(band))}

    return {
        "probability": p,
        "threshold": a.threshold,
        "predicted_class": int(p >= a.threshold),
        "predicted_outcome": "Likely to be completed" if p >= a.threshold else "Likely to be abandoned",
        "likelihood_tier": likelihood_tier(p, a.threshold),
        "tree_interval": (float(low), float(high)),
        "tree_share_above_threshold": votes_above,
        "observed_similar": observed,
        "margin": p - a.threshold,
    }


# ---------------------------------------------------------------------------
# Step 3: segment assignment
# ---------------------------------------------------------------------------
def to_cluster_space(encoded: pd.DataFrame, cluster_scaling: dict) -> pd.DataFrame:
    out = encoded.copy()
    for c, (mean, std) in cluster_scaling.items():
        out[c] = (out[c] - mean) / std
    return out


def nearest_centroid(X: np.ndarray, centroids: pd.DataFrame) -> np.ndarray:
    C = centroids.to_numpy()
    d = ((X[:, None, :] - C[None, :, :]) ** 2).sum(axis=2) if len(X) < 2000 else _chunked_distances(X, C)
    return centroids.index.to_numpy()[d.argmin(axis=1)]


def _chunked_distances(X, C, chunk=5000):
    return np.vstack([((X[i:i + chunk, None, :] - C[None, :, :]) ** 2).sum(axis=2) for i in range(0, len(X), chunk)])


def assign_segment(a: Artifacts, encoded: pd.DataFrame) -> dict:
    X = to_cluster_space(encoded, a.cluster_scaling).to_numpy()
    distances = np.sqrt(((X[:, None, :] - a.centroids.to_numpy()[None, :, :]) ** 2).sum(axis=2))[0]
    order = np.argsort(distances)
    segment = int(a.centroids.index[order[0]])
    runner_up = int(a.centroids.index[order[1]])
    s = a.segment_profiles.loc[segment]
    return {
        "segment": segment,
        "name": s["name"],
        "distance": float(distances[order[0]]),
        "runner_up": runner_up,
        "runner_up_name": a.segment_profiles.loc[runner_up, "name"],
        # Ratio close to 1 means the booking sits between two segments.
        "distance_ratio": float(distances[order[0]] / distances[order[1]]),
        "profile": s.to_dict(),
        "text": describe_segment(segment, s, len(a.segment_profiles)),
    }


def describe_segment(segment: int, s: pd.Series, total: int) -> str:
    """Same wording as describe_segment() in the Generative AI notebook."""
    return (f"\"{s['name']}\" (segment {segment} of {total}): {int(s['bookings']):,} bookings ({s['share_pct']:.1f}% of all). "
            f"Completion rate {s['completion_rate']:.1%}. Typical booking: {s['median_purchase_lead']:.0f} days ahead, "
            f"{s['median_length_of_stay']:.0f}-day stay, {s['mean_passengers']:.1f} passengers. "
            f"Requests extra baggage {s['extra_baggage_rate']:.0%}, preferred seat {s['preferred_seat_rate']:.0%}, "
            f"meals {s['meal_rate']:.0%} of the time.")


# ---------------------------------------------------------------------------
# Step 4: prompt placeholders and Gemini briefing
# ---------------------------------------------------------------------------
DRIVER_LABELS = {
    "booking_origin": ("Booking origin (country the booking was made from)", lambda b: b["booking_origin"]),
    "route": ("Route", lambda b: b["route"]),
    "flight_duration": ("Flight duration", lambda b: f"{b['flight_duration']} hours"),
    "length_of_stay": ("Length of stay", lambda b: f"{b['length_of_stay']} days"),
    "total_extra_services": ("Number of extra services requested", lambda b: str(sum(int(b[c]) for c in SERVICE_COLUMNS))),
    "purchase_lead": ("Days between booking and departure", lambda b: f"{b['purchase_lead']} days"),
    "sales_channel": ("Sales channel", lambda b: b["sales_channel"]),
    "wants_preferred_seat": ("Requested a preferred seat", lambda b: "yes" if b["wants_preferred_seat"] else "no"),
    "wants_extra_baggage": ("Requested extra baggage", lambda b: "yes" if b["wants_extra_baggage"] else "no"),
    "wants_in_flight_meals": ("Requested in-flight meals", lambda b: "yes" if b["wants_in_flight_meals"] else "no"),
    "flight_hour": ("Departure hour", lambda b: f"{int(b['flight_hour']):02d}:00"),
    "num_passengers": ("Number of passengers", lambda b: str(b["num_passengers"])),
}


def top_drivers(importance: pd.DataFrame, n: int = 5) -> list[str]:
    def base(name):
        for prefix in ONE_HOT_COLUMNS:
            if name.startswith(prefix):
                return prefix
        return name
    rank = (importance.assign(feature=importance["feature"].map(base))
            .groupby("feature")["permutation_importance_mean"].sum().sort_values(ascending=False))
    return [f for f in rank.index if f in DRIVER_LABELS][:n]


def group_rate(a: Artifacts, column: str, value) -> tuple[float | None, int]:
    group = a.raw.loc[a.train_mask & a.raw[column].eq(value), "booking_complete"]
    return (float(group.mean()) if len(group) else None), int(len(group))


def build_case(a: Artifacts, profile: dict, prediction: dict, segment: dict | None) -> dict:
    """Fill the placeholders shared by Template 1 and Template 2 (same format as the notebook)."""
    b = profile
    services = [name for col, name in [("wants_extra_baggage", "extra baggage"),
                                       ("wants_preferred_seat", "a preferred seat"),
                                       ("wants_in_flight_meals", "in-flight meals")] if b[col]]
    booking_profile = "\n".join([
        f"- Passengers: {b['num_passengers']}",
        f"- Sales channel: {b['sales_channel']}",
        f"- Trip type: {b['trip_type']}",
        f"- Booked {b['purchase_lead']} days before departure",
        f"- Length of stay: {b['length_of_stay']} days",
        f"- Flight: {DAY_NAMES[b['flight_day']]} at {int(b['flight_hour']):02d}:00 on route {b['route']} ({b['flight_duration']} hours)",
        f"- Booking origin: {b['booking_origin']}",
        f"- Extra services requested: {', '.join(services) if services else 'none'}",
    ])

    def context(column, label):
        rate, n = group_rate(a, column, b[column])
        if rate is None:
            return f"- {label} {b[column]}: no training bookings, so no historical rate is available"
        return f"- {label} {b[column]}: {rate:.1%} completed ({n:,} training bookings)"

    drivers = "\n".join(f"{i}. {DRIVER_LABELS[f][0]}: this booking = {DRIVER_LABELS[f][1](b)}"
                        for i, f in enumerate(a.top_drivers, 1))
    p = prediction["probability"]
    return {
        "booking_profile": booking_profile,
        "completion_probability": f"{p:.1%}",
        "decision_threshold": f"{a.threshold:.0%}",
        "predicted_outcome": prediction["predicted_outcome"],
        "likelihood_tier": prediction["likelihood_tier"],
        "baseline_rate": f"{a.baseline_rate:.1%}",
        "origin_context": context("booking_origin", "Bookings from"),
        "route_context": context("route", "Bookings on route"),
        "top_model_drivers": drivers,
        "segment_profile": segment["text"] if segment else "Segment information is not available.",
    }


def load_template1() -> dict:
    return json.loads((GENAI_DIR / "prompts" / "T1_structured_executive_briefing.json").read_text(encoding="utf-8"))


def fill_template(template_id: str, case: dict) -> tuple[str | None, str]:
    """Return (system_instruction, user_prompt) for T1 or T2."""
    if template_id == "T1":
        t1 = load_template1()
        return t1["system_instruction"], t1["user_template"].format(**{k: case[k] for k in t1["placeholders"]})
    if template_id == "T2":
        if str(GENAI_DIR) not in sys.path:
            sys.path.insert(0, str(GENAI_DIR))
        from template2 import build_template2
        return None, build_template2(case)
    raise ValueError(f"Unknown template: {template_id}")


def generation_settings() -> tuple[str, dict, str]:
    """Model name and settings from Generative_AI/api_config_template.py (shared with the notebook)."""
    if str(GENAI_DIR) not in sys.path:
        sys.path.insert(0, str(GENAI_DIR))
    import api_config_template as cfg
    return cfg.MODEL_NAME, dict(cfg.GENERATION_SETTINGS), cfg.THINKING_LEVEL


# The dashboard uses the lowest-cost Gemini text model open to new keys ($0.25 / $1.50 per 1M
# input / output tokens, free tier available). Part B tested the templates with gemini-3.6-flash;
# set GEMINI_MODEL to use it.
DEFAULT_GEMINI_MODEL = "gemini-3.1-flash-lite"


def generate_briefing(template_id: str, case: dict, api_key: str, model_name: str | None = None) -> dict:
    """Send one filled template to Gemini. The key is passed in memory and never logged."""
    from google import genai
    from google.genai import types

    _, settings, thinking = generation_settings()
    model_name = model_name or os.environ.get("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL
    system, prompt = fill_template(template_id, case)
    config = types.GenerateContentConfig(system_instruction=system,
                                         thinking_config=types.ThinkingConfig(thinking_level=thinking),
                                         **settings)
    client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=60000))
    start = time.perf_counter()
    try:
        response = client.models.generate_content(model=model_name, contents=prompt, config=config)
    except Exception as error:
        # SDK messages can include request details, so only the status code is shown.
        code = getattr(error, "code", None)
        reason = {400: "the request or key was rejected", 403: "the key is not allowed to use this model",
                  404: f"model {model_name} is not available to this key",
                  429: "too many requests; the free tier limits requests per minute, try again in a minute"}.get(code)
        raise RuntimeError(f"Gemini request failed ({code or type(error).__name__}"
                           + (f": {reason}" if reason else "") + ").") from None
    text = (response.text or "").strip()
    if not text:
        raise RuntimeError("Gemini returned an empty response.")
    return {"template_id": template_id, "model": model_name, "prompt": prompt, "response": text,
            "word_count": len(text.split()), "response_seconds": round(time.perf_counter() - start, 2)}


def get_api_key(secrets=None) -> str | None:
    """Streamlit secrets first (deployed app), then the environment or a local .env file."""
    try:
        if secrets is not None and "GEMINI_API_KEY" in secrets:
            return secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    if not os.environ.get("GEMINI_API_KEY"):
        try:
            from dotenv import load_dotenv
            load_dotenv(ROOT / ".env")
        except ImportError:
            pass
    return os.environ.get("GEMINI_API_KEY") or None


# ---------------------------------------------------------------------------
# One call for the whole flow
# ---------------------------------------------------------------------------
def run_pipeline(a: Artifacts, profile: dict) -> dict:
    """User inputs -> prediction with confidence -> segment -> prompt placeholders.

    The Gemini call is separate (generate_briefing) so the dashboard only calls the
    API when the user asks for a briefing.
    """
    encoded = encode_booking(a, profile)
    prediction = predict(a, encoded)
    segment = assign_segment(a, encoded)
    case = build_case(a, profile, prediction, segment)
    return {"booking_profile": profile, "prediction": prediction, "segment": segment, "case": case}


def profile_from_row(a: Artifacts, row_id: int) -> dict:
    r = a.raw.loc[row_id]
    out = {c: r[c] for c in INPUT_COLUMNS}
    for c in ["num_passengers", "purchase_lead", "length_of_stay", "flight_hour", *SERVICE_COLUMNS]:
        out[c] = int(out[c])
    out["flight_duration"] = float(out["flight_duration"])
    return out
