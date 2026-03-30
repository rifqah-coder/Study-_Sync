import streamlit as st
from datetime import datetime, date
import pandas as pd
import os

st.set_page_config(page_title="Assignment Hub", layout="wide", page_icon="🎯")

# --- INITIALIZE SESSION STATE ---
if 'assignments' not in st.session_state:
    st.session_state.assignments = []
if 'editing_index' not in st.session_state:
    st.session_state.editing_index = None

# --- STYLING ---
st.markdown("""
<style>
    .main-card { background-color: #1e2130; border-radius: 12px; padding: 20px; margin-bottom: 20px; border-top: 4px solid #4f46e5; }
    .date-badge { background-color: #31364a; padding: 5px 12px; border-radius: 8px; color: #e2e8f0; font-weight: bold; display: inline-block; margin-bottom: 10px; }
    .pill { float: right; padding: 6px 18px; border-radius: 20px; font-size: 1.1rem; font-weight: 800; text-transform: uppercase; }
    .pill-hard { background-color: #ef4444; color: white; }
    .pill-easy { background-color: #10b981; color: white; }
    .stProgress > div > div > div > div { background-color: #4f46e5; }
</style>
""", unsafe_allow_html=True)


# --- DATA LOGIC ---
def load_from_csv():
    if os.path.exists("my_tasks.csv"):
        df = pd.read_csv("my_tasks.csv")
        df = df.fillna("")  # Fixes the "float" error for empty cells
        if 'diff' not in df.columns:
            df['diff'] = "EASY"
        df['date'] = pd.to_datetime(df['date']).dt.date
        return df.to_dict('records')
    return []


def save_to_csv():
    df = pd.DataFrame(st.session_state.assignments)
    df.to_csv("my_tasks.csv", index=False)


# Load data only once
if not st.session_state.assignments:
    st.session_state.assignments = load_from_csv()

# --- INTERFACE ---
st.title("🎯 Assignment Hub")

if not st.session_state.assignments:
    st.info("No assignments found. Use the sidebar to add your first task!")
else:
    # Sort by date
    sorted_items = sorted(enumerate(st.session_state.assignments), key=lambda x: x[1]['date'])
    due_urgent = [i for i in sorted_items if (i[1]['date'] - date.today()).days <= 1]
    due_later = [i for i in sorted_items if (i[1]['date'] - date.today()).days > 1]


    def render_list(items, section_title, emoji):
        st.subheader(f"{emoji} {section_title}")
        for idx, a in items:
            days_rem = (a['date'] - date.today()).days
            diff_val = a.get('diff', 'EASY')
            pill_class = "pill-hard" if diff_val == "HARD" else "pill-easy"

            group_val = str(a.get('group', ''))
            group_disp = f" | 👥 Group: {group_val}" if group_val and group_val != "nan" else " | 👤 Individual"

            st.markdown(f"""
                <div class="main-card">
                    <span class="pill {pill_class}">{diff_val}</span>
                    <div class="date-badge">📅 {a['date'].strftime('%d %b, %Y')}</div>
                    <h2 style="margin: 5px 0;">{a['title']}</h2>
                    <p style="color: #94a3b8; font-size: 0.9rem;">
                        📚 Course: {a['course']} {group_disp}
                    </p>
                </div>
            """, unsafe_allow_html=True)

            col_prog, col_edit, col_del = st.columns([4, 0.5, 0.5])
            with col_prog:
                if days_rem == 0:
                    st.error("🚨 DUE TODAY")
                elif days_rem < 0:
                    st.error("⌛ OVERDUE")
                else:
                    prog = max(0, min(100, (14 - days_rem) * 7))
                    st.progress(prog / 100, text=f"⏳ {days_rem} days remaining")

            with col_edit:
                if st.button("📝", key=f"ed_{idx}"):
                    st.session_state.editing_index = idx
                    st.switch_page("pages/1_➕_Add_Assignment.py")

            with col_del:
                if st.button("🗑️", key=f"del_{idx}"):
                    st.session_state.assignments.pop(idx)
                    save_to_csv()
                    st.rerun()
            st.write("---")


    if due_urgent: render_list(due_urgent, "Due Very Soon", "🚨")
    if due_later: render_list(due_later, "Upcoming Assignments", "📅")