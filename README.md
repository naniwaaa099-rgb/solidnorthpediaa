
# Milestone Quiz (200 items) — Navigation + ratio fix

- **Next/Previous** now use reliable `on_click` handlers with unique keys.
- After submitting, the feedback line shows the running **ratio** (correct/attempted).
- HTML tag rendering fixed (no escaped quotes).

## Run
```bash
pip install -r requirements.txt
streamlit run milestone_quiz.py
```

## Deploy
Upload both files to a public GitHub repo and set **Main file path** to `milestone_quiz.py` in Streamlit Cloud.
