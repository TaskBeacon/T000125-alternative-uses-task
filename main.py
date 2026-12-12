from contextlib import nullcontext
from functools import partial
from pathlib import Path
import pandas as pd
from psychopy import core
from psyflow import (BlockUnit,StimBank,StimUnit,SubInfo,TaskSettings,context_from_config,
    initialize_exp,initialize_triggers,load_config,parse_task_run_options,runtime_context)
from src.run_trial import run_trial
from src.utils import prepare_protocol

MODES=('human','qa','sim')
DEFAULT_CONFIG_BY_MODE={'human':'config/config.yaml','qa':'config/config_qa.yaml','sim':'config/config_scripted_sim.yaml'}

def run(options):
    task_root=Path(__file__).resolve().parent
    cfg=load_config(str(options.config_path))
    settings=TaskSettings.from_dict(cfg['task_config'])
    prepare_protocol(settings,cfg['raw'],options.mode)
    ctx=context_from_config(task_dir=task_root,config=cfg,mode=options.mode) if options.mode in ('qa','sim') else None
    with runtime_context(ctx) if ctx else nullcontext():
        subject={'subject_id':'synthetic125'} if ctx else SubInfo(cfg['subform_config']).collect()
        settings.add_subinfo(subject)
        if ctx:
            ctx.output_dir.mkdir(parents=True,exist_ok=True)
            settings.save_path=str(ctx.output_dir)
            settings.res_file=str(ctx.output_dir/('qa_trace.csv' if options.mode=='qa' else 'sim_trace.csv'))
            settings.log_file=str(ctx.output_dir/'psychopy.log')
            settings.json_file=str(ctx.output_dir/'settings.json')
        settings.triggers=cfg['trigger_config']
        trigger_runtime=initialize_triggers(mock=True) if ctx else initialize_triggers(cfg)
        win,kb=initialize_exp(settings)
        stim_bank=StimBank(win,cfg['stim_config']).preload_all()
        stim_bank.get('editor').editable=False
        settings.save_to_json()
        trigger_runtime.send(settings.triggers['experiment_start'])
        StimUnit('instruction',win,kb,runtime=trigger_runtime).add_stim(stim_bank.get('instruction')).wait_and_continue(
            keys=[settings.continue_key])
        block=BlockUnit(block_id='aut',block_idx=0,settings=settings,window=win,keyboard=kb,
                        seed=settings.block_seed[0],n_trials=int(settings.total_trials))
        block.generate_conditions(condition_labels=settings.conditions,weights=settings.resolve_condition_weights())
        block.run_trial(partial(run_trial,stim_bank=stim_bank,trigger_runtime=trigger_runtime,block_id='aut',block_idx=0))
        rows=[]
        block.to_dict(rows)
        path=Path(settings.res_file);path.parent.mkdir(parents=True,exist_ok=True)
        pd.DataFrame(rows).to_csv(path,index=False)
        StimUnit('good_bye',win,kb,runtime=trigger_runtime).add_stim(stim_bank.get('good_bye')).wait_and_continue(keys=[settings.continue_key])
        trigger_runtime.send(settings.triggers['experiment_end'])
        trigger_runtime.close();win.close();core.quit()

def main():
    run(parse_task_run_options(task_root=Path(__file__).resolve().parent,description='Alternative Uses Task',
        default_config_by_mode=DEFAULT_CONFIG_BY_MODE,modes=MODES))

if __name__=='__main__':
    main()
