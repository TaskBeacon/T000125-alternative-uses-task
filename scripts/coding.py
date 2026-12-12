"""Offline AUT coding. No automatic semantic judgment or fabricated ratings.

Run pack on one or more reduced trial rows; privately retain manifest.json.
Give each rater only their own JSON plus codebook. Run score after real coding.
"""
import argparse
import copy
import csv
import hashlib
import json
import random
import secrets
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.utils import OBJECT_NAMES, split_ideas

CATEGORIES=['support_weight','construction','container','protection','cleaning','clothing',
            'play_art','sound_signal','tool','decoration','gardening','other']
FIELDS=['valid','duplicate_of','category','originality','feasibility','note']

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def write(path,payload):
    Path(path).write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def _validate_source(row):
    """Accept a reduced research export in either JSON or CSV representation."""
    synthetic = row.get('synthetic_fixture')
    if row.get('run_mode') != 'human' or not (synthetic is False or synthetic in ('false', 'False')):
        raise ValueError('Only identified human exports can enter research coding')
    subject = str(row.get('subject_id', ''))
    if not subject.isascii() or not subject.isdigit() or len(subject)!=3 or not 101<=int(subject)<=999:
        raise ValueError('Expected an anonymous study code from 101 to 999')
    condition = row.get('condition')
    if condition not in OBJECT_NAMES or row.get('object_name') != OBJECT_NAMES[condition]:
        raise ValueError('Object and condition disagree')
    text = row.get('generation_response_text')
    if not isinstance(text,str):
        raise ValueError('Missing buffer. A deliberately blank buffer must be an empty string')
    if (row.get('coding_status')!='pending_human_review'
            or str(row.get('submitted_segment_count'))!=str(len(split_ideas(text)))
            or any(row.get(field) not in ('',None) for field in ('fluency','originality','flexibility','feasibility'))):
        raise ValueError('Expected an unscored export with matching segment count')
    if (str(row.get('requested_duration_s')) not in ('120','120.0')
            or not str(row.get('trial_id','')).isdigit() or not str(row.get('schedule_seed','')).isdigit()):
        raise ValueError('Missing trial metadata or wrong text window')


def _digest(row):
    return hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def _item(item_id,row):
    ideas = split_ideas(row['generation_response_text'])
    return dict(item_id=item_id,object_name=row['object_name'],
                responses=[dict(response_id=i,text=idea) for i,idea in enumerate(ideas,1)])


def pack(rows,outdir):
    """Opaque IDs omit demographic, condition/group, time and source participant IDs."""
    if not rows:raise ValueError('No objects to code')
    items=[];linkage=[]
    for row in rows:
        _validate_source(row)
        item_id=secrets.token_hex(12)
        items.append(_item(item_id,row))
        linkage.append(dict(item_id=item_id,source=row,sha256=hashlib.sha256(row['generation_response_text'].encode()).hexdigest(),
                            source_sha256=_digest(row)))
    out=Path(outdir)
    out.mkdir(parents=True,exist_ok=False)
    write(out/'manifest.json',dict(schema='aut125-v1',items=items,private_linkage=linkage))
    for label in ('A','B'):
        rated=[]
        for item in items:
            clone=copy.deepcopy(item)
            clone['reviewed']=False
            for response in clone['responses']:
                response.update(valid=None,duplicate_of=None,category=None,originality=None,feasibility=None,note='')
            rated.append(clone)
        random.SystemRandom().shuffle(rated)
        write(out/f'rater_{label}.json',dict(schema='aut125-v1',rater_id='',independence_attested=False,
            identity_blinding_attested=False,codebook_version='aut125-v1',items=rated))
    write(out/'adjudication.json',dict(schema='aut125-v1',adjudicator_id='',decisions=[]))
    return out

def _index(items,key):
    result={item[key]:item for item in items}
    if len(result)!=len(items):raise ValueError(f'duplicate {key}')
    return result

def _validate_codes(responses):
    byid=_index(responses,'response_id')
    for r in responses:
        if type(r['valid']) is not bool:raise ValueError('valid must be true or false')
        if r['category'] not in CATEGORIES:raise ValueError('unknown category')
        for field in ('originality','feasibility'):
            if type(r[field]) is not int or not 1<=r[field]<=5:raise ValueError(f'{field} must be integer1..5')
        if not isinstance(r['note'],str):raise ValueError('note must be text')
        if r['category']=='other' and not r['note'].strip():raise ValueError('other requires note')
        dup=r['duplicate_of']
        if dup is not None:
            if type(dup) is not int or dup not in byid or dup>=r['response_id']:
                raise ValueError('duplicate must reference earlier response in same item')
            original=byid[dup]
            if not original['valid'] or original['duplicate_of'] is not None:
                raise ValueError('duplicate reference cannot be rejected or chained')

def validate_rater(manifest,rater):
    if not isinstance(rater.get('rater_id'),str) or not rater['rater_id'].strip():raise ValueError('missing rater identity')
    if rater.get('independence_attested') is not True or rater.get('identity_blinding_attested') is not True:
        raise ValueError('rater must attest independence and identity blinding')
    if rater.get('codebook_version')!='aut125-v1':raise ValueError('codebook version mismatch')
    expected=_index(manifest['items'],'item_id');actual=_index(rater['items'],'item_id')
    if actual.keys()!=expected.keys():raise ValueError('missing or unexpected item')
    for item_id,item in actual.items():
        if item.get('reviewed') is not True:raise ValueError('every item, including blank, requires explicit review')
        original=expected[item_id]
        if item['object_name']!=original['object_name']:raise ValueError('object altered')
        if [(r['response_id'],r['text']) for r in item['responses']] != [(r['response_id'],r['text']) for r in original['responses']]:
            raise ValueError('response text/order altered')
        _validate_codes(item['responses'])
    return actual

def score(manifest,a,b,adjudication=None):
    links=_index(manifest.get('private_linkage',[]),'item_id')
    items=_index(manifest['items'],'item_id')
    if not items or links.keys()!=items.keys():
        raise ValueError('Manifest has missing or unexpected private linkage')
    for item_id,link in links.items():
        source=link['source']
        _validate_source(source)
        if (link.get('source_sha256')!=_digest(source)
                or link.get('sha256')!=hashlib.sha256(source['generation_response_text'].encode()).hexdigest()
                or _item(item_id,source)!=items[item_id]):
            raise ValueError('Source record, manifest, or linkage has changed')
    ra=validate_rater(manifest,a);rb=validate_rater(manifest,b)
    aid=a['rater_id'].strip().casefold();bid=b['rater_id'].strip().casefold()
    if aid==bid:raise ValueError('two distinct raters are required')
    adjudication=adjudication or dict(adjudicator_id='',decisions=[])
    decisions={}
    for d in adjudication['decisions']:
        key=(d['item_id'],d['response_id'])
        if key in decisions:raise ValueError('duplicate adjudication')
        decisions[key]=d
    if decisions:
        judge=adjudication['adjudicator_id'].strip().casefold()
        if not judge or judge in (aid,bid):raise ValueError('adjudicator must be a third person')
    conflicts=[];resolved=[];used=set();agreement=[]
    for item in manifest['items']:
        item_id=item['item_id'];merged=[]
        for x,y in zip(ra[item_id]['responses'],rb[item_id]['responses']):
            key=(item_id,x['response_id'])
            fields=[f for f in ('valid','duplicate_of','category') if x[f]!=y[f]]
            fields += [f for f in ('originality','feasibility') if abs(x[f]-y[f])>1]
            agreement.append(dict(item_id=item_id,response_id=x['response_id'],
                                  disagreement_fields=[f for f in FIELDS[:-1] if x[f]!=y[f]]))
            value=copy.deepcopy(x)
            if fields:
                if key not in decisions:
                    conflicts.append(dict(item_id=item_id,response_id=x['response_id'],fields=fields));continue
                d=decisions[key];used.add(key)
                if not isinstance(d.get('reason'),str) or not d['reason'].strip():raise ValueError('adjudication requires reason')
                if type(d['valid']) is not bool or d['category'] not in CATEGORIES:raise ValueError('invalid adjudicated validity/category')
                if any(type(d[f]) is not int or not 1<=d[f]<=5 for f in ('originality','feasibility')):raise ValueError('adjudicated ratings must be integers1..5')
                if not isinstance(d['note'],str) or (d['category']=='other' and not d['note'].strip()):raise ValueError('invalid adjudicated note')
                if d['duplicate_of'] is not None and type(d['duplicate_of']) is not int:raise ValueError('invalid adjudicated duplicate')
                value.update({f:d[f] for f in FIELDS})
                value['adjudication_reason']=d['reason']
            else:
                value['originality']=(x['originality']+y['originality'])/2
                value['feasibility']=(x['feasibility']+y['feasibility'])/2
            merged.append(value)
        resolved.append(dict(item_id=item_id,object_name=item['object_name'],responses=merged))
    if set(decisions)!=used:raise ValueError('unexpected or unnecessary adjudication')
    if conflicts:
        return dict(status='pending_adjudication',conflicts=conflicts,metrics=None,agreement=agreement)
    # Validate final duplicate links after reconciliation, not only within raters.
    for item in resolved:
        byid=_index(item['responses'],'response_id')
        for r in item['responses']:
            dup=r['duplicate_of']
            if dup is not None and (dup not in byid or dup>=r['response_id'] or not byid[dup]['valid'] or byid[dup]['duplicate_of'] is not None):
                raise ValueError('final duplicate links inconsistent; revise adjudication')
    metrics=[]
    for item in resolved:
        valid=[r for r in item['responses'] if r['valid'] and r['duplicate_of'] is None]
        eligible=[r for r in valid if r['feasibility']>=3]
        metrics.append(dict(item_id=item['item_id'],object_name=item['object_name'],coding_status='human_coded',
            submitted_segment_count=len(item['responses']),valid_unique_count=len(valid),
            fluency=len(eligible),originality=sum(r['originality'] for r in eligible)/len(eligible) if eligible else None,
            flexibility=len({r['category'] for r in eligible}),
            feasibility=sum(r['feasibility'] for r in valid)/len(valid) if valid else None,
            feasible_proportion=len(eligible)/len(valid) if valid else None))
    return dict(status='human_coded',rater_ids=[a['rater_id'],b['rater_id']],
                adjudicator_id=adjudication.get('adjudicator_id') if used else None,
                metrics=metrics,agreement=agreement,resolved=resolved,
                attestation_note='Identity and independence declarations are operator attestations, not authenticated credentials. No reliability coefficient inferred.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('pack');p.add_argument('--input',required=True);p.add_argument('--out',required=True)
    s=sub.add_parser('score');s.add_argument('--manifest',required=True);s.add_argument('--a',required=True);s.add_argument('--b',required=True);s.add_argument('--adjudication');s.add_argument('--out',required=True)
    args=parser.parse_args()
    if args.command=='pack':
        if args.input.endswith('.csv'):
            with open(args.input,encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
        else:rows=read(args.input)
        print(pack(rows,args.out))
    else:
        result=score(read(args.manifest),read(args.a),read(args.b),read(args.adjudication) if args.adjudication else None)
        write(args.out,result);print(result['status'])
        return 0 if result['status']=='human_coded' else 2
    return 0

if __name__=='__main__':
    raise SystemExit(main())
