from psyflow import StimUnit, next_trial_id, set_trial_context
from .utils import pending_outcome


def run_trial(win,kb,settings,condition,stim_bank,trigger_runtime,block_id=None,block_idx=None):
    trial_id=next_trial_id()
    object_name=settings.object_names[condition]
    row=dict(trial_id=trial_id,block_id=block_id,block_idx=block_idx,condition=condition,
             subject_id=settings.subject_id,run_mode=settings.run_mode,schedule_seed=settings.block_seed[0],
             object_name=object_name,requested_duration_s=settings.generation_duration,
             synthetic_fixture=bool(getattr(settings,'synthetic_fixture',False)))
    ready=StimUnit('ready',win,kb,runtime=trigger_runtime).add_stim(stim_bank.get('ready'))
    set_trial_context(ready,trial_id=trial_id,phase='ready',deadline_s=None,valid_keys=[settings.continue_key],
                      block_id=block_id,condition_id=condition,stim_id='ready')
    ready.wait_and_continue(keys=[settings.continue_key]).to_dict(row)
    editor=stim_bank.rebuild('editor',update_cache=True,
        text=getattr(settings,'synthetic_text_by_object',{}).get(condition,''),editable=True)
    editor.hasFocus=True
    generation=StimUnit('generation',win,kb,runtime=trigger_runtime).add_stim(
        stim_bank.get_and_format('object_prompt',object_name=object_name)).add_stim(
        stim_bank.get('generation_hint')).add_stim(editor).add_stim(stim_bank.get('entry_hint'))
    set_trial_context(generation,trial_id=trial_id,phase='generation',deadline_s=settings.generation_duration,
        valid_keys=settings.generation_keys,block_id=block_id,condition_id=condition,stim_id='object_prompt+editor+generation_hint+entry_hint',
        task_factors={'object_name':object_name,'response_mode':'whole_buffer_text'})
    generation.capture_response(keys=settings.generation_keys,duration=settings.generation_duration,terminate_on_response=False,
        onset_trigger=settings.triggers['generation_onset'],timeout_trigger=settings.triggers['generation_no_return_timeout'])
    editor.editable=False
    editor.hasFocus=False
    response_text=str(editor.getText() or '')
    generation.set_state(response_text=response_text)
    generation.to_dict(row)
    row.update(pending_outcome(response_text))
    saved=StimUnit('saved',win,kb,runtime=trigger_runtime).add_stim(stim_bank.get('saved'))
    set_trial_context(saved,trial_id=trial_id,phase='saved',deadline_s=settings.saved_duration,valid_keys=[],
                      block_id=block_id,condition_id=condition,stim_id='saved')
    saved.show(duration=settings.saved_duration,onset_trigger=settings.triggers['saved_onset']).to_dict(row)
    return row
