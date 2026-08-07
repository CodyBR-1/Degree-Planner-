import streamlit as st
import pandas as pd
from app.db_connect import (
    load_db,
    load_completed_from_db,
    add_completed_to_db,
    remove_completed_from_db,
)
from app.requirements_engine import remaining_required, completed_courses
from app.planner import plan_schedule

st.set_page_config(page_title="Degree Progress Planner", page_icon="🎓", layout="wide")
st.title("🎓 Degree Progress Planner")
st.markdown("---")

try:
    courses_df, requirements, prereqs, history = load_db()
    
    # Pull initial targets from the requirements engine
    engine_completed = set(map(str, completed_courses(history)))
    engine_remaining = set(map(str, remaining_required(requirements, history)))
except Exception as e:
    st.error(f"Error loading required engine source files: {e}")
    st.stop()

if "completed_set" not in st.session_state:
    try:
        db_completed = load_completed_from_db()
        if db_completed:
            st.session_state.completed_set = set(map(str, db_completed))
        else:
            st.session_state.completed_set = engine_completed.copy()
    except Exception:
        st.session_state.completed_set = engine_completed.copy()

degree_scope_ids = engine_completed.union(engine_remaining)
all_course_ids = [
    cid for cid in courses_df["course_id"].astype(str).tolist() 
    if cid in degree_scope_ids
]

st.sidebar.header("Student Overview & Controls")

col1, col2 = st.sidebar.columns(2)
col1.metric("Completed", f"{len(st.session_state.completed_set)}")
col2.metric("Required Courses", f"{len(all_course_ids)}")

st.sidebar.markdown("---")
st.sidebar.subheader("Mark Courses Completed")

selected_completed = st.sidebar.multiselect(
    "Completed courses (select to unmark)",
    options=all_course_ids,
    default=list(st.session_state.completed_set),
)

st.session_state.completed_set = set(selected_completed)

st.sidebar.markdown("### Quick actions")

remaining_list = [c for c in all_course_ids if c not in st.session_state.completed_set]
to_mark = st.sidebar.multiselect("Select remaining to mark completed", options=remaining_list)

if st.sidebar.button("Mark selected as completed"):
    st.session_state.completed_set.update(to_mark)
    st.rerun()

if st.sidebar.button("Unmark selected completed"):
    for cid in selected_completed:
        st.session_state.completed_set.discard(cid)
    st.rerun()

st.sidebar.markdown("---")

if st.sidebar.button("Save changes to database"):
    try:
        db_set = set(map(str, load_completed_from_db()))
    except Exception:
        db_set = set()
        
    to_add = st.session_state.completed_set - db_set
    to_remove = db_set - st.session_state.completed_set
    
    if to_add:
        add_completed_to_db(list(to_add))
    if to_remove:
        remove_completed_from_db(list(to_remove))
        
    st.sidebar.success("Saved changes to database")
    st.rerun()

left, right = st.columns(2)

with left:
    st.subheader("Completed Courses")
    if st.session_state.completed_set:
        completed_df = courses_df[
            courses_df["course_id"].astype(str).isin(list(st.session_state.completed_set))
        ][["course_id", "course_name", "credits"]]
        st.dataframe(completed_df, hide_index=True, use_container_width=True)
    else:
        st.info("No completed courses selected yet.")

with right:
    st.subheader("Remaining Courses")
    remaining_ids_session = [c for c in all_course_ids if c not in st.session_state.completed_set]
    remaining_df = courses_df[
        courses_df["course_id"].astype(str).isin(remaining_ids_session)
    ][["course_id", "course_name", "credits"]]
    st.dataframe(remaining_df, hide_index=True, use_container_width=True)

st.markdown("---")

st.sidebar.markdown("### Planner Settings")
max_credits = st.sidebar.slider("Max allowed credits per term", min_value=3, max_value=21, value=12, step=3)
start_term = st.sidebar.text_input("Target start term", value="Spring 2026")

if st.button("Generate Optimization Graduation Plan", type="primary"):
    with st.spinner("Calculating optimal prerequisite paths..."):
        
        session_completed = set(st.session_state.completed_set)
        session_remaining = [cid for cid in all_course_ids if cid not in session_completed]

        plan = plan_schedule(
            session_remaining, 
            session_completed, 
            courses_df, 
            prereqs, 
            max_credits, 
            start_term
        )

    if not plan:
        st.error("🚨 Execution Deadlock: No valid path can be resolved. Please inspect active data constraints or cyclical prerequisite dependencies.")
    else:
        st.success(f"🏁 Estimated Graduation Target: **{plan[-1]['term']}**")
        
        for term in plan:
            with st.container():
                st.subheader(f"📅 {term['term']}")
                term_data = courses_df[
                    courses_df["course_id"].isin(term["courses"])
                ][["course_id", "course_name", "credits"]]
                
                st.dataframe(term_data, hide_index=True, use_container_width=True)
                st.markdown(f"**Total Term Burden:** `{term['credits']}` Credits")
                st.markdown("---")