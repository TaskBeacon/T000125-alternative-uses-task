"""Native backend text-event integration, not an OS IME or human pilot."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pyglet.window import key
from psyflow import TaskSettings,StimBank,StimUnit,initialize_exp,initialize_triggers,load_config,context_from_config,runtime_context
from src.run_trial import run_trial
from src.utils import prepare_protocol
root=Path(__file__).resolve().parents[1]
out=root/'references/validation';out.mkdir(parents=True,exist_ok=True)
cfg=load_config(str(root/'config/config_qa.yaml'))
ctx=context_from_config(task_dir=root,config=cfg,mode='qa')
with runtime_context(ctx):
    settings=TaskSettings.from_dict(cfg['task_config'])
    prepare_protocol(settings,cfg['raw'],'qa')
    settings.add_subinfo({'subject_id':999})
    settings.generation_duration=5.;settings.saved_duration=.1;settings.triggers=cfg['trigger_config']
    settings.synthetic_text_by_object={}
    win,kb=initialize_exp(settings);bank=StimBank(win,cfg['stim_config']).preload_all()
    bank.get('editor').editable=False
    trigger=initialize_triggers(mock=True)
    editor=bank.get('editor');editor.editable=True;editor.hasFocus=True
    editor.setText('');editor.addCharAtCaret('甲乙丁');editor.caret.index=2
    editor.addCharAtCaret('中文')
    editor.deleteCaretLeft()
    editor.addCharAtCaret('')
    middle_text=editor.getText()
    assert middle_text=='甲乙中丁',middle_text
    editor.editable=False
    bank.get('instruction').draw();win.getMovieFrame(buffer='back');win.saveMovieFrames(str(out/'native_instruction.png'));win.flip()
    original_capture=StimUnit.capture_response
    def capture(unit,*args,**kwargs):
        if unit.label=='generation':
            def enter():
                win.winHandle.dispatch_event('on_text','压住纸张；垫高花盆X')
                win.winHandle.dispatch_event('on_text_motion',key.MOTION_BACKSPACE)
                win.winHandle.dispatch_event('on_text','；压住纸张')
            win.callOnFlip(enter)
        return original_capture(unit,*args,**kwargs)
    StimUnit.capture_response=capture
    try:
        row=run_trial(win,kb,settings,'brick',bank,trigger,block_id='native_backend_synthetic',block_idx=0)
    finally:
        StimUnit.capture_response=original_capture
    for stim in [bank.get_and_format('object_prompt',object_name='砖头'),bank.get('generation_hint'),bank.get('editor'),bank.get('entry_hint')]:stim.draw()
    win.getMovieFrame(buffer='back');win.saveMovieFrames(str(out/'native_typed.png'))
    win.close();trigger.close()
expected='压住纸张；垫高花盆；压住纸张'
report=dict(test='Pyglet backend Unicode text events,backspace and fixed-window capture',expected=expected,
    middle_insertion_after_backspace=middle_text,
    actual=row['generation_response_text'],passed=row['generation_response_text']==expected,
    measured_phase_s=row['generation_close_time']-row['generation_onset_time'],
    limitation='Synthetic backend events. Win32 SendInput unavailable (no interactive foreground window); OS IME unverified.',row=row)
(out/'native_entry.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
assert report['passed'],report
assert row['coding_status']=='pending_human_review' and row['fluency'] is None
print('PASS native Unicode backend events,backspace,raw preservation,pending scores')
