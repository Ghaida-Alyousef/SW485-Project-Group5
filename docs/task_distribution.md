# Task Distribution — Group 5

**Project:** CCO Flight Booking & Passenger Advisory Dashboard  
**Course:** SWE485 — Selected Topics in Software Engineering  
**Repository:** `SW485-Project-Group5`  
**Official Phase 1 deadline:** October 22, 2026  
**Official Phase 2 deadline:** December 3, 2026

This document covers Phase 1 first and then [Phase 2](#phase-2-task-distribution).

## Phase 1 Confirmed Role Allocation

| Member | Student Name | Student ID | Assigned Role |
| --- | --- | --- | --- |
| A | غيداء اليوسف | 444200315 | Part A documentation and repository setup |
| B | غلا آل الشيخ | 444200226 | Data inspection and EDA |
| C | أميرة السيف | 444200329 | Preprocessing and feature engineering |
| D | منار بن دحمان | 444204602 | Supervised Model 1 |
| E | ريم العليان | 444203000 | Supervised Model 2 and evaluation results |
| F | يمنى سعدالدين بيطار | 444204759 | Comparative analysis |

## Phase 1 Responsibilities and Deliverables

### Member A — غيداء اليوسف

- Create the GitHub repository, required folders, and `.gitignore`.
- Maintain `README.md` with member names and IDs, project title, and motivation.
- Document the CCO booking advisory problem and domain selection.
- Write dataset selection and justification, using verified inspection findings from Members B and C.
- Prepare `Dataset/dataset_info.txt` with the Kaggle URL, verified license, and original purpose.
- Maintain this task distribution document and collect each member's own learning reflection.
- Coordinate the documentation sections of `Phase1_Data_Exploration.ipynb` with Members B, C, and F.

**Deliverables:** Repository setup, `.gitignore`, `README.md`, `Dataset/dataset_info.txt`, this document, and Part A introductory documentation.

**Boundary:** Member A coordinates documentation; every member writes and interprets the technical work assigned to her.

### Member B — غلا آل الشيخ

- Inspect the raw data: observations, features, data types, target column, and target classes.
- Calculate mean, standard deviation, minimum, and maximum for applicable numeric features.
- Plot feature distributions using histograms and box plots.
- Examine feature–target relationships, correlations, class distribution, and missing values.
- Write an interpretation beneath each plot and share data quality findings with Member C.

**Deliverables:** Initial inspection and EDA sections in `Phase1_Data_Exploration.ipynb`, with reproducible code, plots, and interpretation.

### Member C — أميرة السيف

- Handle missing values and duplicates; inspect and justify treatment of outliers.
- Define categorical encoding and scaling or normalization where appropriate.
- Engineer, remove, or discretize features only when justified.
- Document each preprocessing decision and identify possible leakage risks.
- Export `Dataset/preprocessed_data.csv` early and share the schema and processing notes with Members D and E.
- Coordinate with the modelers so learned transformations are fitted on training data and within cross-validation folds rather than on the full dataset.

**Deliverables:** Preprocessing sections in `Phase1_Data_Exploration.ipynb`, cleaned CSV, feature definitions, and reproducible preprocessing code.

### Member D — منار بن دحمان

- Choose Supervised Model 1 and justify it using dataset size, feature types, linearity, and interpretability.
- Write well-structured, commented training code.
- Tune hyperparameters and apply 5- or 10-fold cross-validation.
- Calculate accuracy, precision, recall, F1-score, confusion matrix, and ROC-AUC for a binary target.
- Plot a confusion matrix heatmap and ROC curve for a binary target. Include feature importance for a tree-based model or a justified alternative explanation method.
- Save metrics, held-out predictions, tuning results, and plots for Member F.

**Deliverables:** Model 1 sections in `Supervised_Learning/Phase1_Supervised_Learning.ipynb` and saved results in `evaluation_results/`.

### Member E — ريم العليان

- Implement Supervised Model 2 using a different algorithm from Member D's.
- Document algorithm rationale, commented training code, and hyperparameter tuning.
- Use the same split and evaluation protocol as Model 1, including cross-validation and required metrics.
- Plot the confusion matrix, ROC curve for a binary target, and applicable feature importance or a justified alternative explanation method.
- Save evaluation outputs in a reusable format so comparison does not require retraining.

**Deliverables:** Model 2 sections in `Supervised_Learning/Phase1_Supervised_Learning.ipynb` and saved results in `evaluation_results/`.

### Member F — يمنى سعدالدين بيطار

- Compare both models using the saved outputs and explain which performed best for the business objective.
- Analyze misclassified records, error patterns, and classes that were difficult to predict.
- Discuss predictive performance, interpretability, and computational cost.
- Recommend the final model with evidence and state its limitations.
- Write the supervised notebook's conclusion and “Next Steps for Phase 2 Integration.”
- Write “Key Insights & Challenges” in the data exploration notebook using Members B and C's findings.

**Deliverables:** Model comparison, error analysis, final recommendation, Phase 2 integration steps, and the EDA insights section.

## Phase 1 Handoffs and Shared Evaluation Requirements

| Handoff | Required Information |
| --- | --- |
| B → C and A | Dataset dimensions, target/classes, data types, missingness, duplicates, and EDA findings |
| C → D and E | Cleaned CSV, feature schema, target definition, processing decisions, and leakage prevention instructions |
| D ↔ E | Different algorithm choices; agreed split, seed, cross-validation strategy, positive class, and metric definitions |
| D and E → F | Metrics CSVs, held-out labels and predictions, class probabilities/scores, confusion matrices, tuning summaries, and measured runtime |
| B and C → F | Main exploration insights, preprocessing limitations, and challenges |
| All → A | Reviewed documentation, actual contribution evidence, and individually written learning reflections |

Suggested result filenames are `model1_metrics.csv`, `model2_metrics.csv`, `model1_predictions.csv`, and `model2_predictions.csv` under `evaluation_results/`. These files now exist in `Supervised_Learning/evaluation_results/`. Prediction files should retain a consistent held-out record identifier so Member F can compare errors on the same records.

## Phase 1 Proposed Internal Schedule

Only the October 22 deadline is specified by the handbook. The dates below are suggested coordination dates and must be agreed by the team.

| Owner | Milestone | Proposed Internal Deadline |
| --- | --- | --- |
| A | Repository setup and initial documentation | October 11, 2026 |
| B | Initial inspection and EDA handoff | October 13, 2026 |
| C | Cleaned dataset and preprocessing handoff | October 15, 2026 |
| D and E | Model training, tuning, and saved evaluation results | October 18, 2026 |
| F | Comparison, error analysis, and recommendation | October 20, 2026 |
| All; A coordinates | Final review, notebook execution, and documentation | October 21, 2026 |
| Designated LMS submitter | Submit the GitHub link | October 22, 2026 |

Members D and E can prepare model code while preprocessing is underway. Member F can draft comparison criteria early, but performance conclusions depend on actual results.

## Phase 2 Task Distribution

**Official Phase 2 deadline:** December 3, 2026

Roles were rotated from Phase 1, so every member worked on a different component. Every member has an ML component across the two phases.

### Phase 2 Role Allocation

| Member | Student Name | Student ID | Assigned Role |
| --- | --- | --- | --- |
| A | غلا آل الشيخ | 444200226 | Unsupervised learning, algorithm 1 (K-Means) |
| B | منار بن دحمان | 444204602 | Unsupervised learning, algorithm 2 (GMM) and comparison |
| C | أميرة السيف | 444200329 | Generative AI setup and Template 1 |
| D | غيداء اليوسف | 444200315 | Generative AI, Template 2 and analysis |
| E | ريم العليان | 444203000 | Dashboard visual analytics |
| F | يمنى سعدالدين بيطار | 444204759 | Lead reviewer and dashboard integration |

### Member A — غلا آل الشيخ

- Prepare the data: remove the class label and scale the features.
- Implement K-Means and determine the optimal k (elbow plot, silhouette).
- Compute silhouette, Davies-Bouldin and WCSS.
- Write the clustering rationale and algorithm justification.
- Produce `clustered_data.csv`, which every other part depends on.

### Member B — منار بن دحمان

- Implement a second algorithm with a different assumption about cluster shape (GMM).
- Compute the same metrics, plus BCubed precision and recall (optional).
- Compare the two algorithms and choose one with a justification.
- Make the visualizations: PCA/t-SNE projection, cluster size distribution and feature importance per cluster.
- Write the cluster profiles and `cluster_profiles.txt`, the domain meaning of each group and the integration proposal.

### Member C — أميرة السيف

- Choose the model and set up the API, with safe key handling and `api_config_template.py` (no keys).
- Write the `.gitignore` entries for keys.
- Design and document Template 1: name and ID, use case, rationale, structure with placeholders, example input and output, and assumptions and limitations.
- Test Template 1 on at least 3 examples from the dataset.

### Member D — غيداء اليوسف

- Design and document Template 2 with the same documentation fields.
- Test it on at least 3 examples.
- Run the comparison: relevance, completeness, clarity, personalization, safety and hallucinations.
- Compute the quantitative metrics (response length, keyword alignment, Flesch-Kincaid readability, simulated user preference).
- Choose the best template with a justification, and write the ethics and limitations section.
- Write `Generative_AI/docs/prompt_design_rationale.md`.

### Member E — ريم العليان

- Build the interactive components: scenario sliders and filters, prediction confidence display, key driver charts and executive KPI summary cards.
- Build the cluster segmentation view, with a chart of how the clusters relate to booking or passenger behavior.
- Design the layout for an executive audience (clear, uncluttered).
- Take screenshots for the documentation.

### Member F — يمنى سعدالدين بيطار

- Define the interface contract on day one, so the other members know which files and functions the dashboard needs (`docs/interface_contract.md`).
- Build the Streamlit app core: load the best Phase 1 model, the cluster labels and the GenAI call, and connect them in one flow: user inputs, prediction with confidence, cluster assignment, GenAI briefing (`Dashboard/pipeline.py`).
- Deploy the dashboard on Streamlit Community Cloud, with the API key in secrets rather than in the repository.
- Update the README with the UI link, the dashboard setup and the visual analytics integration.
- Review every notebook, check that it runs top to bottom on a fresh kernel, and check that the repository matches the handbook structure.
- Submit the GitHub link on LMS.

### Phase 2 Handoffs and Deadlines

| Handoff | Content | Needed by |
| --- | --- | --- |
| A → B, C, D, E, F | `Unsupervised_Learning/clustered_data.csv` (segment for every booking, keyed by `row_id`) | November 13, 2026 |
| B → C, D, E, F | `cluster_profiles.txt` and `segment_profiles.csv` (segment names and descriptions) | Before the prompt templates |
| C → D, F | Template 1, `api_config_template.py` and the three shared test cases | Before Template 2 testing |
| D → F | Template 2 (`template2.py`) and the recommended template | Before dashboard integration |
| E ↔ F | Dashboard pages and shared data loading | Before deployment |
| All | Final review and submission | December 3, 2026 |

### Phase 2 Individual Contributions

Each summary was written by the member, except Member F's, which describes the integration and review work recorded in this repository.

| Member | Contribution |
| --- | --- |
| A — غلا آل الشيخ (Ghala) | Ghala prepared the dataset, implemented K-Means clustering, evaluated the optimal number of clusters, and calculated the clustering performance metrics. Her work established the foundation for the team's clustering analysis. |
| B — منار بن دحمان (Manar) | Manar implemented and compared a second clustering algorithm, analyzed the resulting clusters, and developed visualizations and cluster profiles to explain the characteristics and meaning of each group. |
| C — أميرة السيف (Amira) | Amira selected and configured the Generative AI model, handled API setup and security, and designed and tested the first prompt template using examples from the dataset. |
| D — غيداء اليوسف (Ghaida) | Ghaida designed and tested the second prompt template, evaluated both templates using qualitative and quantitative metrics, and documented the ethical considerations and limitations of the Generative AI component. |
| E — ريم العليان (Reem) | Reem developed the interactive dashboard, incorporating scenario sliders, filters, prediction confidence, key visualizations, and executive KPI cards to present the project's findings clearly and effectively. |
| F — يمنى سعدالدين بيطار (Yumna) | Yumna defined the interface contract, built the pipeline that connects the Random Forest prediction, the K-Means segment and the Gemini briefing in the dashboard, and deployed it on Streamlit Community Cloud. As lead reviewer, she checked every notebook and the repository against the handbook, completed the README, and submits the GitHub link on LMS. |

## Individual Learning Reflections

Section 3.1 of the handbook asks each member to reflect on her learning. Members A to E wrote their own reflections. Member F's was drafted with the AI assistant from her recorded work, then reviewed and approved by her.

### Phase 2 Reflections

**Ghala (Member A):** Through this task, Ghala learned how to prepare and preprocess data for unsupervised learning, implement K-Means clustering, and evaluate clustering quality using different metrics. She also gained a better understanding of how to determine the optimal number of clusters and justify algorithm selection.

**Manar (Member B):** Manar gained experience implementing and comparing clustering algorithms with different assumptions. She learned how to interpret clustering results, evaluate cluster quality, visualize patterns, and translate data into meaningful groups with real-world implications.

**Amira (Member C):** Amira learned how to integrate Generative AI into a project through API configuration and secure key management. She also gained experience in prompt engineering, designing structured prompt templates, and testing how different inputs influence AI-generated responses.

**Ghaida (Member D):** Ghaida developed her understanding of prompt engineering and learned how to evaluate Generative AI outputs using both qualitative and quantitative metrics. She also gained awareness of AI limitations, ethical considerations, and the importance of identifying hallucinations and ensuring reliable responses.

**Reem (Member E):** Reem gained practical experience developing interactive dashboards and presenting complex analytical results through visualizations. She learned how to design user-friendly interfaces, communicate insights effectively, and make data more accessible through interactive filters, charts, and performance indicators.

**Yumna (Member F):** Yumna learned how to connect separate machine learning components into one working system, by agreeing an interface contract with the team and building the pipeline from booking inputs to the Random Forest prediction, the K-Means segment and the Gemini briefing. Her main challenge was that Phase 1 had not saved the trained model and some notebooks behaved differently on newer library versions; she handled it by retraining the model with the saved settings and checking it matched the Phase 1 results, and by reviewing every notebook against the handbook before deploying the dashboard with the API key kept in secrets.


### Reflection Prompts

The team used these prompts when writing the reflections:

- **Name and role:**
- **Actual contributions:** Which files or notebook sections did you complete? Include relevant commit or pull request references when available.
- **What I learned:** Explain a technical or collaboration skill gained through the work.
- **Challenge and response:** Describe one concrete challenge and how you addressed it.
- **Understanding of the full pipeline:** Explain how your contribution connects to the other members' work.
- **Next improvement:** State what you would improve or learn in Phase 2.

## Shared Responsibilities and Phase 2 Rotation

All members contribute to documentation, interpretation, integration, and final review. Each member should understand the complete pipeline and record her actual contributions rather than relying only on this planned allocation.

The handbook requires every member to participate in at least one ML component across the project. Phase 2 allocation must therefore include an ML role for anyone whose Phase 1 work did not satisfy that requirement. The Phase 2 roles are listed in [Phase 2 Task Distribution](#phase-2-task-distribution).

## Assistive Tool Use

ChatGPT assisted with organizing and drafting the README and this task distribution document from the team's supplied materials and confirmed allocation. Each member must review the relevant content, contribute her own reasoning and technical work, and write her own learning reflection. Record any further assistive tool use accurately in the final submission.

For Phase 2, an AI coding assistant helped draft the Phase 2 section of this document from the role list the team agreed on. The team reviewed it against the actual work.
