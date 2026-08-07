from typing import List, Set, Dict
import pandas as pd

def completed_courses(history_df: pd.DataFrame) -> Set[str]:
    """Extracts a unique set of successfully completed course IDs."""
    if history_df.empty:
        return set()
    is_completed = history_df["status"].str.strip().str.lower() == "completed"
    return set(history_df[is_completed]["course_id"].dropna().tolist())

def required_course_ids(requirements_df: pd.DataFrame) -> Set[str]:
    """Extracts a unique set of all core degree requirement course IDs."""
    if requirements_df.empty:
        return set()
    return set(requirements_df["course_id"].dropna().tolist())

def remaining_required(requirements_df: pd.DataFrame, history_df: pd.DataFrame) -> List[str]:
    """Calculates outstanding required courses."""
    required = required_course_ids(requirements_df)
    completed = completed_courses(history_df)
    return sorted(list(required - completed))

def evaluate_group(group: Dict, history_df: pd.DataFrame) -> Dict:
    """Evaluates electives or pick-lists (e.g., 'Choose 2 of the following 5')."""
    completed = completed_courses(history_df)
    done = [c for c in group["options"] if c in completed]
    remaining_needed = max(0, group["choose"] - len(done))
    remaining_options = [c for c in group["options"] if c not in completed]
    
    return {
        "done": done, 
        "remaining_needed": remaining_needed, 
        "remaining_options": remaining_options
    }