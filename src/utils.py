import re

OBJECT_NAMES = {'brick':'砖头','tin_can':'空铁罐','towel':'毛巾'}


def prepare_protocol(settings, raw, mode):
    short = mode in ('qa', 'sim')
    editor = raw['stimuli']['editor']
    if (editor['type'] != 'textbox' or editor.get('editable') is not True or editor.get('text')
            or bool(getattr(settings, 'synthetic_fixture', False)) != short
            or not short and ('qa' in raw or 'sim' in raw or getattr(settings, 'synthetic_text_by_object', None))):
        raise ValueError('Expected a blank editable buffer and mode-appropriate configuration')
    conditions = settings.conditions
    n = 2 if short else 3
    if (settings.total_blocks != 1 or settings.total_trials != n or settings.trial_per_block != n
            or len(conditions) != n or len(set(conditions)) != n or not set(conditions) <= OBJECT_NAMES.keys()
            or not short and conditions != list(OBJECT_NAMES)
            or settings.condition_weights is not None or settings.object_names != OBJECT_NAMES):
        raise ValueError('Expected distinct, unweighted AUT prompts with matching labels')
    if (settings.continue_key != 'space' or settings.generation_keys != ['return']
            or not short and (settings.generation_duration, settings.saved_duration) != (120, 1)):
        raise ValueError('AUT timings or editing keys disagree with instructions')
    settings.run_mode = mode
    settings.block_seed = [int(settings.overall_seed)]


def split_ideas(text):
    return [part.strip() for part in re.split(r'[;；\r\n]+',str(text)) if part.strip()]

def pending_outcome(text):
    return dict(submitted_segment_count=len(split_ideas(text)),coding_status='pending_human_review',
                fluency=None,originality=None,flexibility=None,feasibility=None)
