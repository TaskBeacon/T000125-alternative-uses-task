from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from src.utils import prepare_protocol


def config(name='config'):
    raw = yaml.safe_load((Path(__file__).parents[1]/'config'/f'{name}.yaml').read_text(encoding='utf8'))
    return SimpleNamespace(**raw['task'], **raw['timing']), raw


def test_valid_protocols_retain_actual_block_seed():
    for name,mode in [('config','human'),('config_qa','qa'),('config_scripted_sim','sim'),('config_sampler_sim','sim')]:
        settings,raw=config(name)
        prepare_protocol(settings,raw,mode)
        assert settings.block_seed == [125031]
        assert settings.run_mode == mode
        if mode!='human':
            assert '两分钟' not in str(raw['stimuli'])


def test_human_rejects_all_short_profiles_and_prefilled_buffers():
    for name in ('config_qa','config_scripted_sim','config_sampler_sim'):
        with pytest.raises(ValueError):
            prepare_protocol(*config(name),'human')
    settings,raw=config()
    raw['stimuli']['editor']['text']='预填'
    with pytest.raises(ValueError):
        prepare_protocol(settings,raw,'human')


def test_human_requires_fixed_duration_distinct_objects_and_blank_answers():
    for key,value in [('conditions',['brick','brick','tin_can']),('condition_weights',[1,2,1]),
                      ('generation_duration',2),('generation_keys',['space']),
                      ('synthetic_text_by_object',{'brick':'预填'})]:
        settings,raw=config()
        setattr(settings,key,value)
        with pytest.raises(ValueError):
            prepare_protocol(settings,raw,'human')
