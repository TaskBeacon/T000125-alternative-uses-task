import re

def split_ideas(text):
    return [part.strip() for part in re.split(r'[;；\r\n]+',str(text)) if part.strip()]

def pending_outcome(text):
    return dict(submitted_segment_count=len(split_ideas(text)),coding_status='pending_human_review',
                fluency=None,originality=None,flexibility=None,feasibility=None)
