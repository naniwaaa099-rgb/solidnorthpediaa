
# milestone_quiz.py  —  200 items, 4×50 modules
# Fixes:
# - Reliable Next/Previous navigation (on_click callbacks + unique keys)
# - Shows running ratio after each submission (correct/attempted)
# - Corrected HTML tag rendering (no escaped quotes)

import streamlit as st
from dataclasses import dataclass
from typing import List, Dict
import random

# ------------------------------
# Data model
# ------------------------------

@dataclass
class Question:
    id: int
    stem: str
    choices: List[str]
    answer: int
    tags: List[str]
    source: str

SOURCE = "Pediatric Board Exam Style Question Bank"

def rotate_choices(choices: List[str], correct_index: int, target_letter_index: int):
    """Rotate list so correct lands on target_letter_index (0=A..3=D)."""
    shift = (correct_index - target_letter_index) % 4
    rotated = choices[shift:] + choices[:shift]
    new_correct = (correct_index - shift) % 4
    return rotated, new_correct

random.seed(2025)

# ------------------------------
# Builders
# ------------------------------

def label_age(mo: float) -> str:
    if mo < 12:
        return f"{int(mo)} months" if mo == int(mo) else f"{mo:.1f} months"
    y = mo/12
    return f"{int(round(y))} years" if abs(y-round(y)) < 1e-6 else f"{y:.1f} years"

def milestone_age_q(qid, skill, correct_mo, opts_mo, target_letter_index):
    stem = f"At what age does a child typically {skill}?"
    base = [label_age(m) for m in opts_mo]
    correct_label = label_age(correct_mo)
    if correct_label not in base:
        base[0] = correct_label
    correct_index = base.index(correct_label)
    final, new_idx = rotate_choices(base, correct_index, target_letter_index)
    return Question(qid, stem, final, new_idx, ["milestones"], SOURCE)

def immunization_school_entry_q(qid, target_letter_index):
    stem = "A 4–6-year-old is due for school-entry vaccines. Which set is correct?"
    choices = [
        "MMR #2, DTaP #5, IPV #4",
        "Hep A #2, Hib booster, PCV13 booster",
        "Varicella #3, HPV #1",
        "Tdap, Hep B booster",
    ]
    final, new_idx = rotate_choices(choices, 0, target_letter_index)
    return Question(qid, stem, final, new_idx, ["immunization"], SOURCE)

def immunization_contra_q(qid, target_letter_index):
    stem = "Which vaccine is contraindicated in a severely immunocompromised child?"
    choices = ["IPV", "Hepatitis B", "MMR", "DTaP"]
    final, new_idx = rotate_choices(choices, 2, target_letter_index)
    return Question(qid, stem, final, new_idx, ["immunization"], SOURCE)

def mmr_outbreak_timing_q(qid, target_letter_index):
    stem = "A child received MMR at 9 months due to an outbreak. When should routine doses be given next?"
    choices = [
        "At 12 months and again at 4–6 years",
        "At 15 months only",
        "At 2 years only",
        "No further doses required",
    ]
    final, new_idx = rotate_choices(choices, 0, target_letter_index)
    return Question(qid, stem, final, new_idx, ["immunization"], SOURCE)

def amox_dose_q(qid, weight_kg, dose_mgkgday, divisions, target_letter_index):
    total = int(round(weight_kg * dose_mgkgday))
    stem = (f"A {weight_kg:.1f}-kg child needs amoxicillin {dose_mgkgday} mg/kg/day "
            f"in {divisions} divided doses. What is the total daily dose?")
    vals = [int(round(v)) for v in [total*0.5, total, total*0.83, total*1.11]]
    correct_index = vals.index(total)
    choices = [f"{v} mg" for v in vals]
    final, new_idx = rotate_choices(choices, correct_index, target_letter_index)
    return Question(qid, stem, final, new_idx, ["computation","pharmacology"], SOURCE)

def weight_growth_q(qid, birth_wt, months, target_letter_index):
    if months <= 5:
        expected = round(birth_wt * 2, 1)
        stem = f"A term newborn weighs {birth_wt:.1f} kg. Expected weight at {months} months (~doubles) is:"
    else:
        expected = round(birth_wt * 3, 1)
        stem = f"A term newborn weighs {birth_wt:.1f} kg. Expected weight at {months} months (~triples by 12 mo) is:"
    vals = [round(expected + d, 1) for d in [-1.5, 0.0, 1.0, -0.7]]
    correct_index = vals.index(expected)
    choices = [f"{v} kg" for v in vals]
    final, new_idx = rotate_choices(choices, correct_index, target_letter_index)
    return Question(qid, stem, final, new_idx, ["computation","growth"], SOURCE)

def corrected_age_q(qid, ga_weeks, chrono_months, target_letter_index):
    prem_w = 40 - ga_weeks
    corrected = round((chrono_months - prem_w/4.0)*2)/2.0
    opts = [corrected, corrected-1.0, corrected-0.5, corrected+0.5]
    opts = [x if x>0 else 0.5 for x in opts]
    labels = [label_age(x) for x in opts]
    correct_label = label_age(corrected if corrected>0 else 0.5)
    correct_index = labels.index(correct_label)
    stem = (f"Infant born at {ga_weeks} weeks’ gestation is now {label_age(chrono_months)} (chronological). "
            f"Corrected age is closest to:")
    final, new_idx = rotate_choices(labels, correct_index, target_letter_index)
    return Question(qid, stem, final, new_idx, ["computation","growth"], SOURCE)

# ------------------------------
# Build EXACTLY 200 items
# ------------------------------

QUESTIONS: List[Question] = []
qid = 1

# Milestones = 80 items (20 skills × 4 rotations)
skills = [
    ("achieve a social smile", 2, [1, 2, 6, 12]),
    ("roll front to back", 4, [2, 4, 6, 9]),
    ("roll back to front", 5, [4, 5, 6, 9]),
    ("sit without support", 6, [4, 6, 9, 12]),
    ("pull to stand", 9, [6, 9, 12, 15]),
    ("cruise along furniture", 10, [8, 10, 12, 15]),
    ("walk independently", 13, [9, 12, 13, 18]),
    ("use a pincer grasp", 10, [6, 9, 10, 12]),
    ("say first real word", 12, [9, 12, 15, 18]),
    ("combine two-word phrases", 19, [18, 19, 24, 30]),
    ("scribble spontaneously", 18, [12, 15, 18, 24]),
    ("stack a 6-cube tower", 24, [18, 24, 30, 36]),
    ("copy a circle", 36, [24, 36, 42, 48]),
    ("copy a square", 48, [36, 42, 48, 60]),
    ("copy a triangle", 60, [48, 54, 60, 72]),
    ("ride a tricycle", 36, [24, 36, 48, 60]),
    ("hop on one foot", 48, [36, 48, 54, 60]),
    ("skip", 60, [48, 54, 60, 72]),
    ("show stranger anxiety", 7, [4, 7, 12, 18]),
    ("achieve daytime toileting", 36, [24, 30, 36, 48]),
]
for i, (skill, correct, opts) in enumerate(skills*4):
    letter = i % 4
    QUESTIONS.append(milestone_age_q(qid, skill, correct, opts, letter)); qid += 1

# Immunizations = 80 items
for i in range(30):
    QUESTIONS.append(immunization_school_entry_q(qid, i % 4)); qid += 1
for i in range(30):
    QUESTIONS.append(immunization_contra_q(qid, (i+1) % 4)); qid += 1
for i in range(20):
    QUESTIONS.append(mmr_outbreak_timing_q(qid, (i+2) % 4)); qid += 1

# Computations = 40 items
weights = [10.0, 11.5, 12.0, 14.0, 16.0, 18.0, 13.0, 15.5]
for i, w in enumerate(weights*2):   # 16
    QUESTIONS.append(amox_dose_q(qid, w, 90, 2, i % 4)); qid += 1

birth_wts = [2.6, 2.8, 3.0, 3.2, 3.4, 3.6, 4.0]
months_list = [4, 5, 12, 12]
count = 0
for bw in birth_wts:
    for m in months_list:
        if count >= 14:
            break
        QUESTIONS.append(weight_growth_q(qid, bw, m, count % 4)); qid += 1
        count += 1
    if count >= 14:
        break

ga_list = [28, 30, 32, 34, 36]
chrono = [4, 6, 9, 10, 12]
for i, (ga, cm) in enumerate(zip(ga_list*2, chrono*2)):  # 10
    QUESTIONS.append(corrected_age_q(qid, ga, cm, i % 4)); qid += 1

assert len(QUESTIONS) == 200, f"Built {len(QUESTIONS)} items, expected 200"

# ------------------------------
# Modules
# ------------------------------

MODULES: Dict[str, List[Question]] = {
    "Module 1 (Q1–50)": QUESTIONS[:50],
    "Module 2 (Q51–100)": QUESTIONS[50:100],
    "Module 3 (Q101–150)": QUESTIONS[100:150],
    "Module 4 (Q151–200)": QUESTIONS[150:],
    "All (200 items)": QUESTIONS
}

# ------------------------------
# App helpers & UI
# ------------------------------

def init_state():
    if "module" not in st.session_state:
        st.session_state.module = "Module 1 (Q1–50)"
    if "order" not in st.session_state:
        st.session_state.order = list(range(len(MODULES[st.session_state.module])))
    if "current" not in st.session_state:
        st.session_state.current = 0
    if "correct" not in st.session_state:
        st.session_state.correct = 0
    if "attempted" not in st.session_state:
        st.session_state.attempted = 0
    if "answered" not in st.session_state:
        st.session_state.answered = {}
    if "missed" not in st.session_state:
        st.session_state.missed = {}
    if "review_mode" not in st.session_state:
        st.session_state.review_mode = False
    if "shuffle" not in st.session_state:
        st.session_state.shuffle = False

def reset_quiz():
    bank = MODULES[st.session_state.module]
    st.session_state.order = list(range(len(bank)))
    if st.session_state.shuffle:
        random.shuffle(st.session_state.order)
    st.session_state.current = 0
    st.session_state.correct = 0
    st.session_state.attempted = 0
    st.session_state.answered = {}
    st.session_state.missed = {}
    st.session_state.review_mode = False

def current_question() -> Question:
    bank = MODULES[st.session_state.module]
    idx = st.session_state.order[st.session_state.current]
    return bank[idx]

def apply_style():
    st.markdown(
        """
        <style>
        div.block-container {max-width: 900px;}
        .pill {display:inline-block; padding: 2px 8px; border-radius: 999px;
               background: #f1f5f9; margin-right:6px; font-size:.8rem;}
        @media (prefers-color-scheme: dark) {.pill{background:#111827;color:#e5e7eb}}
        </style>
        """,
        unsafe_allow_html=True
    )

def next_question():
    if st.session_state.current < len(MODULES[st.session_state.module]) - 1:
        st.session_state.current += 1

def prev_question():
    if st.session_state.current > 0:
        st.session_state.current -= 1

def sidebar_controls():
    with st.sidebar:
        st.header("Settings")
        module = st.selectbox("Module", list(MODULES.keys()), index=list(MODULES.keys()).index(st.session_state.module))
        if module != st.session_state.module:
            st.session_state.module = module
            reset_quiz()

        st.session_state.shuffle = st.checkbox("Shuffle questions", value=st.session_state.shuffle)

        if st.button("Restart"):
            reset_quiz()

        st.divider()
        ratio = f"{st.session_state.correct}/{st.session_state.attempted}" if st.session_state.attempted else "0/0"
        st.metric("Score", ratio)

        if st.session_state.missed:
            if st.button("Review missed"):
                st.session_state.review_mode = True

def run_question():
    q = current_question()
    st.subheader(f"Question {st.session_state.current + 1} of {len(MODULES[st.session_state.module])}")
    st.progress((st.session_state.current + 1) / len(MODULES[st.session_state.module]))
    st.write(q.stem)
    if q.tags:
        st.markdown(" ".join([f"<span class='pill'>{t}</span>" for t in q.tags]), unsafe_allow_html=True)

    choice = st.radio("Select one answer", q.choices, index=None, key=f"choice_{q.id}")

    # Submit block
    if st.button("Submit", key=f"submit_{q.id}", use_container_width=True):
        if choice is None:
            st.warning("Please choose an answer.")
            return
        if q.id in st.session_state.answered:
            st.info("Already answered. Use Next to move on.")
            return

        selected = q.choices.index(choice)
        st.session_state.answered[q.id] = selected
        st.session_state.attempted += 1
        if selected == q.answer:
            st.session_state.correct += 1
        ratio_now = f"{st.session_state.correct}/{st.session_state.attempted}"

        if selected == q.answer:
            st.success(f"✅ Correct — {ratio_now}")
        else:
            st.session_state.missed[q.id] = q
            st.error(f"❌ Incorrect — correct answer: **{q.choices[q.answer]}**  •  {ratio_now}")

        with st.expander("Explanation / Source"):
            st.write("Derived from common boards-style facts (milestones, immunizations, computations).")
            st.caption(f"Source: {q.source}")

    # Navigation with on_click to make sure state advances
    cols = st.columns(2)
    with cols[0]:
        st.button("◀️ Previous", key=f"prev_{q.id}", on_click=prev_question, disabled=st.session_state.current == 0, use_container_width=True)
    with cols[1]:
        st.button("Next ▶️", key=f"next_{q.id}", on_click=next_question, disabled=st.session_state.current >= len(MODULES[st.session_state.module]) - 1, use_container_width=True)

def review_missed():
    st.subheader("Review missed items")
    if not st.session_state.missed:
        st.info("Nothing to review yet.")
        return
    for q in st.session_state.missed.values():
        st.markdown("---")
        st.write(f"**{q.stem}**")
        st.write(f"✅ **Answer:** {q.choices[q.answer]}")
        st.caption(f"Tags: {', '.join(q.tags)} • Source: {q.source}")

def main():
    st.set_page_config(page_title="Milestone Quiz (200 items)", page_icon="🩺", layout="centered")
    apply_style()
    init_state()

    st.title("Milestone Quiz")
    st.caption("Single Best Answer • Instant feedback • 200 items • Four 50‑item modules")
    sidebar_controls()

    if st.session_state.review_mode:
        review_missed()
    else:
        run_question()

if __name__ == "__main__":
    main()
