from typing import List, Dict, Set
import pandas as pd
from app.eligibility import has_all_prereqs

TERMS = ["Spring", "Summer", "Fall"]

def next_term(term: str) -> str:
    """Increments academic term cleanly (e.g., 'Fall 2026' -> 'Spring 2027')."""
    try:
        name, year = term.split()
        year = int(year)
        idx = TERMS.index(name)
        if idx == len(TERMS) - 1:
            return f"{TERMS[0]} {year + 1}"
        return f"{TERMS[idx + 1]} {year}"
    except (ValueError, IndexError):
        raise ValueError(f"Invalid term format received: '{term}'. Expected format: 'Season YYYY'")

def plan_schedule(remaining: List[str],
                  completed: Set[str],
                  courses_df: pd.DataFrame,
                  prereqs_df: pd.DataFrame,
                  max_credits_per_term: int = 12,
                  start_term: str = "Spring 2026") -> List[Dict]:
    """
    Generates a legal term-by-term sequence map for outstanding graduation requirements.
    Optimized to use O(1) dictionary maps instead of heavy pandas queries inside loop blocks.
    """
    schedule = []
    current_term = start_term
    remaining_set = set(remaining)
    completed_set = set(completed)

    course_credits = dict(zip(courses_df["course_id"], courses_df["credits"]))
    course_availability = dict(zip(courses_df["course_id"], courses_df["offered_terms"].str.lower()))

    loop_guard = 0
    while remaining_set and loop_guard < 100:
        loop_guard += 1
        term_name = current_term.split()[0].lower()
        
        eligible = []
        for c in remaining_set:
            if has_all_prereqs(c, completed_set, prereqs_df):
                offered_string = course_availability.get(c, "varies")
                if term_name in offered_string or "varies" in offered_string:
                    eligible.append(c)
        
        eligible = sorted(eligible)
        term_courses = []
        term_credits = 0

        for c in eligible:
            credits = int(course_credits.get(c, 3)) 
            if term_credits + credits <= max_credits_per_term:
                term_courses.append(c)
                term_credits += credits

        if not term_courses:
            eligible_prereq_only = [c for c in remaining_set if has_all_prereqs(c, completed_set, prereqs_df)]
            if eligible_prereq_only:
                current_term = next_term(current_term)
                continue
            break

        schedule.append({
            "term": current_term, 
            "courses": term_courses, 
            "credits": term_credits
        })

        for c in term_courses:
            completed_set.add(c)
            remaining_set.remove(c)

        current_term = next_term(current_term)

    return schedule