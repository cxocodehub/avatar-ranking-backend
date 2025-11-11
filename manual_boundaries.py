from typing import List, Tuple, Dict

# Manual question boundaries - only specify START points
# End points are automatically calculated as start of next question
QUESTION_BOUNDARIES = {
    3: [(1, 200), (2, 900)],  # Page 3 has bold question numbers
    4: [(1, 150), (2, 750)],
    5: [(3, 150), (4, 750)],
    6: [(5, 150), (6, 750)],
    7: [(7, 150), (8, 750)],
    8: [(9, 150), (10, 750)],
    9: [(11, 150), (12, 750)],
    10: [(13, 150), (14, 750)],
    11: [(15, 150), (16, 750)],
    12: [(17, 150), (18, 750)],
    13: [(19, 150)],  # Single question - goes to end of page
    14: [(20, 150)],  # Single question - goes to end of page
    15: [(21, 150), (22, 750)],
    16: [(23, 150), (24, 750)],
    17: [(25, 150)],  # Single question - goes to end of page
    18: [(26, 150), (27, 750)],
    19: [(28, 150), (29, 750)],
    20: [(30, 150), (31, 750)],
    21: [(32, 150)],  # Single question - goes to end of page
    22: [(33, 150)],  # Single question - goes to end of page
    23: [(34, 150), (35, 750)]
}

def get_manual_boundaries(page_num: int) -> List[Tuple[int, Tuple[int, int]]]:
    """Get manually defined question boundaries for a page"""
    if page_num not in QUESTION_BOUNDARIES:
        return []
    
    page_questions = QUESTION_BOUNDARIES[page_num]
    boundaries = []
    
    for i, (q_num, y_start) in enumerate(page_questions):
        # End point is start of next question or end of page (1684)
        if i + 1 < len(page_questions):
            y_end = page_questions[i + 1][1]  # Start of next question
        else:
            y_end = 1684  # End of page
        
        boundaries.append((q_num, (y_start, y_end)))
    
    return boundaries