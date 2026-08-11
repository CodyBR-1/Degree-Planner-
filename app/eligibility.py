from typing import Set, List
import pandas as pd

def get_prereqs_for(course_id: str, prereq_df: pd.DataFrame) -> List[str]:

    return prereq_df[prereq_df["course_id"] == course_id]["prereq_id"].tolist()

def has_all_prereqs(course_id: str, completed: Set[str], prereq_df: pd.DataFrame) -> bool:

    needed = get_prereqs_for(course_id, prereq_df)
    return all(pr in completed for pr in needed)

def eligible_courses(candidates: List[str], completed: Set[str], prereq_df: pd.DataFrame) -> List[str]:

    return [c for c in candidates if has_all_prereqs(c, completed, prereq_df)] 