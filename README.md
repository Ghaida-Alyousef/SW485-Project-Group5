# CCO Flight Booking & Passenger Advisory Dashboard

**Course:** SWE485 — Selected Topics in Software Engineering  
**Institution:** Software Engineering Department, King Saud University  
**Group:** 5  
**Repository name:** `SW485-Project-Group5`

## Team Members

Names are retained in Arabic as provided in the group sheet to avoid guessing official English spellings.

Roles were rotated between the phases, so the member letters differ.

| Student Name | Student ID | Phase 1 Responsibility | Phase 2 Responsibility |
| --- | --- | --- | --- |
| غيداء اليوسف | 444200315 | A: Part A documentation and repository setup | D: Generative AI, Template 2 and template comparison |
| غلا آل الشيخ | 444200226 | B: Data inspection and exploratory data analysis | A: Unsupervised learning, K-Means (algorithm 1) |
| أميرة السيف | 444200329 | C: Preprocessing and feature engineering | C: Generative AI setup and Template 1 |
| منار بن دحمان | 444204602 | D: Supervised Model 1 | B: Unsupervised learning, GMM (algorithm 2) and comparison |
| ريم العليان | 444203000 | E: Supervised Model 2 and evaluation results | E: Dashboard visual analytics |
| يمنى سعدالدين بيطار | 444204759 | F: Comparative analysis and final recommendation | F: Lead reviewer and dashboard integration |

The detailed responsibilities, handoffs, deadlines, each member's Phase 2 contribution, and the learning reflection template for both phases are in [docs/task_distribution.md](docs/task_distribution.md).

## Project Overview and Motivation

This project develops an executive classification and decision-support system for a Chief Commercial Officer (CCO) in the airline industry. The planned dashboard combines booking predictions, passenger segmentation, and Generative AI explanations to help commercial managers understand booking behavior and prioritize potential interventions.

Booking completion is commercially relevant because incomplete bookings represent opportunities for further investigation and customer engagement. An airline booking dataset provides a practical setting for comparing classification methods and connecting their outputs to an executive advisory workflow.

## Problem Definition and Domain Selection

**Domain:** Airline commercial operations and passenger booking analytics.

**Business problem:** Commercial managers need to identify booking attempts that are less likely to be completed and understand the associated booking characteristics. Reviewing individual records manually does not provide a consistent way to prioritize attention or summarize patterns.

**Classification task:** Predict whether a booking will be completed (`booking_complete`: 0 = incomplete, 1 = completed) using 13 booking and passenger-related features. This is a binary classification problem.

**Intended decision support:** Present estimated booking completion likelihood, relevant model drivers, passenger segments, and suggested commercial actions. Example actions include targeted re-engagement or reviewing ancillary bundles. Model associations will inform hypotheses; they will not establish that an intervention causes higher conversion.

The system is an academic prototype. Real pricing and intervention decisions would require additional data and validation. The dataset does not include price, so the dashboard will not claim to estimate the effect of price changes.

## Dataset Selection and Justification

**Selected dataset:** Airlines Seat Booking  
**Provider:** anandshaw2001 on Kaggle  
**Source:** [Kaggle dataset page](https://www.kaggle.com/datasets/anandshaw2001/airlines-booking-csv/data)

The supplied domain approval screenshot identifies the project as a **Chief Commercial Officer (CCO) Flight Booking & Passenger Advisory Dashboard**.

| Criterion | Justification |
| --- | --- |
| Relevance | The dataset contains airline booking records with sales channel, trip type, purchase lead time, route, booking origin, flight duration, and optional service preferences. Its target, `booking_complete`, directly matches the CCO booking advisory problem. |
|Completeness|  50,000 bookings, 13 input features, and no missing values. This meets the handbook requirements of several hundred rows, at least 10–15 features, and at least two classes. |
| Quality |No missing values. 719 fully duplicated rows were found; since there is no booking ID, they were kept and a group-aware split was used. The target is imbalanced (85.04% incomplete, 14.96% completed), which is handled in evaluation. |
| Accessibility | The data is a single CSV file that can be read directly in Python. The raw file is kept unchanged in `Dataset/customer_booking.csv`.|

The source URL, license, and original purpose are recorded in [Dataset/dataset_info.txt](Dataset/dataset_info.txt).

## Phase 1 Results at a Glance

| Item | Result |
| --- | --- |
| Dataset | 50,000 bookings, 13 input features, binary target `booking_complete` |
| Class balance | 85% incomplete, 15% completed |
| Models compared | Random Forest and Logistic Regression |
| Evaluation | 5-fold grouped cross-validation and a held-out test set of 10,011 bookings |
| Best model | **Random Forest** |
| Test ROC-AUC | **0.782** (Logistic Regression: 0.691) |
| Test F1-score (completed class) | **0.438** at threshold 0.19 (Logistic Regression: 0.354 at threshold 0.16) |
| Strongest predictor | Booking origin |

## Phase 1 Scope

**Handbook deadline: October 22, 2026.**

1. Define the problem and justify the selected dataset.
2. Inspect the data and document feature and target distributions, statistical summaries, relationships, and key insights.
3. Document preprocessing and feature engineering with justifications.
4. Train at least two different supervised classification algorithms and justify their selection.
5. Tune hyperparameters and use 5- or 10-fold cross-validation.
6. Evaluate accuracy, precision, recall, F1-score, confusion matrices, and ROC-AUC for a binary target; include suitable visualizations.
7. Compare errors, interpretability, and computational cost, then recommend a model for Phase 2.

Both models use the same target definition, train/test split, cross-validation folds, and evaluation metrics, so the comparison is fair. Encoders and the scaler were fitted on the training data only to prevent data leakage.

## Phase 1 Repository Structure

| Path | Purpose |
| --- | --- |
| `README.md` | Project overview, motivation, team details, results, and navigation |
| `.gitignore` | Excludes secrets, local environments, caches, and notebook checkpoints |
| `Dataset/customer_booking.csv` | Original downloaded CSV, unchanged |
| `Dataset/dataset_info.txt` | Source URL, license, and original purpose |
| `Dataset/preprocessed_data.csv` | Encoded and scaled data for modeling, with a `data_split` column marking training and testing rows |
| `Dataset/train_preprocessed.csv`, `Dataset/test_preprocessed.csv` | The same training and testing sets saved separately |
| `Phase1_Data_Exploration.ipynb` | Problem statement, dataset justification, inspection, EDA, preprocessing, and insights |
| `Supervised_Learning/Phase1_Supervised_Learning.ipynb` | Both models, tuning, evaluation, comparison, and Phase 2 next steps |
| `Supervised_Learning/evaluation_results/` | Saved metrics, test predictions, cross-validation folds, tuning results, and feature importance for both models |
| `Supervised_Learning/plots/` | Evaluation plots for both models |
| `docs/task_distribution.md` | Individual responsibilities, handoffs, deadlines, contributions, and learning reflections |

## Phase 2 Repository Structure

| Path | Purpose |
| --- | --- |
| `Unsupervised_Learning/Phase2_Unsupervised_Learning.ipynb` | K-Means and GMM clustering, comparison, segment profiles and integration with Phase 1 predictions |
| `Unsupervised_Learning/clustered_data.csv` | Final K-Means segment (`cluster`) for every booking, keyed by `row_id` |
| `Unsupervised_Learning/clustering_results/` | Metrics, GMM labels, segment profiles and plots |
| `Generative_AI/Phase2_Generative_AI.ipynb` | Model selection, Template 1 and Template 2 design, testing, comparison and ethics |
| `Generative_AI/prompts/`, `Generative_AI/template2.py` | The two prompt templates used by the dashboard |
| `Generative_AI/api_config_template.py` | Shared Gemini model and generation settings (no keys) |
| `Generative_AI/example_outputs/` | Saved prompts and Gemini responses for the three test cases |
| `Generative_AI/docs/prompt_design_rationale.md` | Template 2 design, evaluation rubric and template selection |
| `Dashboard/` | Streamlit app: `app.py` (entry point), `pipeline.py` (integration), page modules and `requirements.txt` |
| `docs/interface_contract.md` | Files and functions each part provides to the dashboard |
| `.streamlit/` | Dashboard theme and an example secrets file |
| `docs/screenshots/` | Screenshots of the live dashboard |

## How to Run

1. Open `Supervised_Learning/Phase1_Supervised_Learning.ipynb` in Google Colab or Jupyter and run all cells. If the local data file is not found, the notebook reads it directly from this GitHub repository.
2. The results are saved in `evaluation_results/` and the plots in `plots/`, next to the notebook.

The results in this repository were produced in Google Colab with scikit-learn 1.6.1 and random seed 42. The Random Forest hyperparameter search takes about 35 minutes on a free Colab session. Running on a different computer can produce slightly different cross-validation folds.

For Phase 2, the clustering notebook is `Unsupervised_Learning/Phase2_Unsupervised_Learning.ipynb`. Its saved outputs are the final segments that the Generative AI part and the dashboard use. Rerunning it with different library versions can change the clusters, so it does not need to be rerun. Run `Generative_AI/Phase2_Generative_AI.ipynb` from the `Generative_AI` folder. Without a `GEMINI_API_KEY`, the Generative AI notebook displays the saved outputs instead of calling the API. See [Dashboard](#dashboard) to run the app.

## Phase 2 Overview

**Handbook deadline: December 3, 2026.**

Phase 2 connects three parts into one decision-support flow for the CCO:

```
booking inputs ──► Random Forest prediction + confidence ──► K-Means passenger segment ──► Gemini executive briefing
```

| Part | Result | Main files |
| --- | --- | --- |
| A. Unsupervised learning | K-Means (k = 7) chosen over GMM (k = 5): Silhouette 0.159 vs 0.096, Davies–Bouldin 1.63 vs 2.76. Seven named passenger segments, from "Top market (Australia)" (5.4% completion) to "Extra-service lovers" (23.8%). | `Phase2_Unsupervised_Learning.ipynb`, `Unsupervised_Learning/` |
| B. Generative AI | Two prompt templates tested on the same three held-out bookings with Gemini 3.6 Flash. T1 (Structured Executive Briefing) is the default dashboard briefing. T2 v1.1 (Segment-Aware Action Plan) is an optional view that needs review before use. | `Generative_AI/` |
| C. Dashboard | Streamlit app with executive KPIs, key driver charts, segment analytics and a scenario page that runs the full pipeline for one booking. | `Dashboard/` |

## Dashboard

**Live dashboard:** [sw485-project-group5-rtzixegavb3jwep9loxndk.streamlit.app](https://sw485-project-group5-rtzixegavb3jwep9loxndk.streamlit.app/)

The app is hosted on Streamlit Community Cloud. If it has been idle, it may show a short "wake up" screen and take about a minute to load.

### What the dashboard shows

| Page | Content |
| --- | --- |
| Executive Overview | Booking and completion KPIs, and completion by channel, trip type, lead time and origin. The sidebar filters apply to every chart. |
| Scenario Analysis | **The integrated pipeline.** Enter a booking, or load one of the 10,011 held-out test bookings. The page shows the completion probability against the 0.19 threshold, the likelihood tier and three kinds of confidence information: agreement between the 300 trees, the observed completion rate of held-out bookings with a similar score, and the model's test ROC-AUC, precision and recall. It also shows the booking's K-Means segment and a Gemini briefing (T1 or T2) generated from these values. The exact prompt is shown under the briefing. |
| Key Booking Drivers | Random Forest permutation importance (global), and the observed completion rate for any selected feature |
| Passenger Segmentation | Segment sizes, completion rates, characteristics heatmap, PCA map and a per-segment profile |

### Screenshots

Taken from the [live dashboard](https://sw485-project-group5-rtzixegavb3jwep9loxndk.streamlit.app/). The Scenario Analysis screenshots use held-out test booking #11278.

**Executive Overview:** KPI summary cards and completion charts, with the sidebar filters.

![Executive Overview](docs/screenshots/1_executive_overview.png)

**Scenario Analysis, step 1:** booking inputs as scenario sliders and selectors. A held-out test booking can be loaded instead.

![Scenario inputs](docs/screenshots/2_scenario_inputs.png)

**Scenario Analysis, steps 2 and 3:** the completion probability against the 0.19 threshold, the confidence metrics and the assigned K-Means segment.

![Prediction, confidence and segment](docs/screenshots/3_scenario_prediction_segment.png)

**Scenario Analysis, step 4:** the Gemini executive briefing (Template 1) generated from the prediction and segment.

![Executive briefing](docs/screenshots/4_scenario_briefing.png)

**Key Booking Drivers:** global Random Forest importance and the observed completion rate for a selected feature.

![Key Booking Drivers](docs/screenshots/5_key_booking_drivers.png)

**Passenger Segmentation:** segment sizes, completion rates and characteristics.

![Passenger Segmentation](docs/screenshots/6_passenger_segmentation.png)

### How the parts are integrated

The integration logic is in `Dashboard/pipeline.py`. The files and fields each part provides are listed in [docs/interface_contract.md](docs/interface_contract.md).

- **Prediction.** Phase 1 saved the tuned hyperparameters, not a model file, so the dashboard retrains the Random Forest on the same training rows when it starts. This takes about 10–30 seconds and only happens on the first visit. The retrained model gives a test ROC-AUC of 0.782, the same as Phase 1, and the same decision for 99.2% of test bookings. The small differences come from the scikit-learn version. The sidebar's *Pipeline checks* panel shows these numbers.
- **Encoding.** A new booking is encoded with the Phase 1 transformations, re-created from the training rows: frequency encoding for route and origin, standardisation and one-hot encoding. The app checks that these transformations reproduce `Dataset/preprocessed_data.csv` exactly.
- **Segment.** The booking is assigned to the nearest K-Means centroid in the clustering space. This reproduces the saved cluster labels for 99.99% of the 50,000 bookings.
- **Briefing.** The prompt placeholders are built in the same format as `Phase2_Generative_AI.ipynb`, and T1 and T2 use the same model settings. Gemini is only called when the user clicks *Generate briefing*. To keep costs low, the dashboard defaults to `gemini-3.1-flash-lite`, the cheapest Gemini text model available to new API keys. Part B evaluated the templates with `gemini-3.6-flash`, which can be selected by setting `GEMINI_MODEL`.

### Run the dashboard locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r Dashboard/requirements.txt
streamlit run Dashboard/app.py
```

The dashboard works without an API key: every chart and prediction is shown, and the briefing section displays the prompt it would send. To enable live briefings, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` (or `.env.example` to `.env`) and add a free `GEMINI_API_KEY` from [Google AI Studio](https://aistudio.google.com/apikey). The copies (`secrets.toml` and `.env`) are git-ignored. Never put a real key in the `.example` files, because those are committed.

### Deploy on Streamlit Community Cloud

Streamlit Community Cloud can deploy only from a repository where the account has admin rights. The live app is therefore deployed from a fork of this repository (`Yumna152/SW485-Project-Group5`), which is synced with `main` after each merge.

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with a GitHub account that has admin rights on the repository (the owner's account, or a fork).
2. Choose **Create app**, then **Deploy a public app from GitHub**. Select the repository, the `main` branch and the main file path `Dashboard/app.py`.
3. Under **Advanced settings**, choose Python 3.12 and paste `GEMINI_API_KEY = "…"` into **Secrets**. The key is stored by Streamlit and never committed to the repository.
4. Deploy, then put the app URL in the *Live dashboard* line above.

## Collaboration and Assistive Tools

Each member is responsible for documenting and interpreting her own work and reviewing the full pipeline. One designated member submits the GitHub link through LMS.

The handbook asks every group to explain any assistive tools it used. We used them as follows:

| Tool | Used for |
| --- | --- |
| ChatGPT | Organizing and drafting the Phase 1 README and the Phase 1 task distribution from the handbook, the approved domain information and the team's role allocation |
| Codex | Phase 2 Template 2 work: prompt revisions, the reproducible baseline evaluation, rubric drafting and local verification |
| An AI coding assistant | Phase 2 dashboard integration (`Dashboard/pipeline.py`, the scenario page, the interface contract, deployment files and the dashboard sections of this README), the Phase 2 task distribution, and organizing Member D's existing material into sections 5–10 of the Generative AI notebook and into `prompt_design_rationale.md` |

**All AI-generated content was reviewed and revised by the team.** Each member checked and corrected the parts that describe her own work, and the analysis, results, conclusions and personal reflections are the team's own. Google Gemini is part of the system itself (it writes the executive briefings) and is documented in the Generative AI notebook.
