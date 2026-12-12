import copy
import tempfile
import unittest
from pathlib import Path
from scripts.coding import pack,read,score
from src.utils import pending_outcome,split_ideas

class CodingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        # In-memory synthetic examples shaped like research exports.
        common=dict(subject_id='711',group='SECRET_GROUP',schedule_seed=125031,requested_duration_s=120,
                    run_mode='human',synthetic_fixture=False,coding_status='pending_human_review')
        self.folder=pack([dict(**common,trial_id=2,condition='brick',submitted_segment_count=4,
            object_name='砖头',generation_response_text='压住纸张；垫高花盆；压住纸张；飞到月球'),
            dict(**common,trial_id=3,condition='towel',submitted_segment_count=0,object_name='毛巾',generation_response_text='')],Path(self.tmp.name)/'pack')
        self.m=read(self.folder/'manifest.json')
        self.a=read(self.folder/'rater_A.json');self.b=read(self.folder/'rater_B.json')
        for name,rater in [('synthetic_A',self.a),('synthetic_B',self.b)]:
            rater.update(rater_id=name,independence_attested=True,identity_blinding_attested=True)
            for item in rater['items']:
                item['reviewed']=True
                for r in item['responses']:
                    r.update(valid=True,duplicate_of=1 if r['response_id']==3 else None,
                             category='support_weight' if r['response_id']!=4 else 'tool',
                             originality=2 if r['response_id']!=4 else 5,
                             feasibility=5 if r['response_id']!=4 else 1,note='SYNTHETIC TEST ONLY')
    def tearDown(self):self.tmp.cleanup()
    def test_blinding_and_pending(self):
        for f in ['rater_A.json','rater_B.json']:
            text=(self.folder/f).read_text(encoding='utf-8')
            self.assertNotIn('SECRET_',text)
            self.assertNotIn('subject_id',text)
        self.assertEqual(split_ideas('用途； ;第二\n第三'),['用途','第二','第三'])
        self.assertEqual(pending_outcome('')['coding_status'],'pending_human_review')
        self.assertIsNone(pending_outcome('')['fluency'])
    def test_rejects_synthetic_mixed_short_and_incomplete_sources(self):
        source=self.m['private_linkage'][0]['source']
        for patch in ({'run_mode':'demo'},{'run_mode':'qa'},{'run_mode':'sim'},{'synthetic_fixture':'True'},
                      {'run_mode':None},{'generation_response_text':None},{'requested_duration_s':2},
                      {'submitted_segment_count':1},{'object_name':'毛巾'},{'originality':2}):
            folder=Path(self.tmp.name)/'bad'
            with self.assertRaises(ValueError):pack([source,{**source,**patch}],folder)
            self.assertFalse(folder.exists())
        csv_record={k:str(v) for k,v in source.items()}
        pack([csv_record],Path(self.tmp.name)/'valid_csv')

    def test_rejects_damaged_linkage_and_source(self):
        for key,value in [('subject_id',444),('run_mode','demo'),('generation_response_text','一；二；三；四')]:
            m=copy.deepcopy(self.m)
            m['private_linkage'][0]['source'][key]=value
            with self.assertRaises(ValueError):score(m,self.a,self.b)
        self.m['private_linkage'].pop()
        with self.assertRaises(ValueError):score(self.m,self.a,self.b)

    def test_independent_metrics_and_empty(self):
        result=score(self.m,self.a,self.b)
        brick=result['metrics'][0];blank=result['metrics'][1]
        self.assertEqual((brick['fluency'],brick['originality'],brick['flexibility']),(2,2,1))
        self.assertAlmostEqual(brick['feasibility'],11/3)
        self.assertEqual(blank['fluency'],0);self.assertIsNone(blank['originality'])
        self.assertIsNone(blank['feasibility'])
    def test_missing_same_identity_and_text_tamper_rejected(self):
        cases=[]
        b=copy.deepcopy(self.b);b['rater_id']=self.a['rater_id'];cases.append(b)
        b=copy.deepcopy(self.b);b['items'][0]['reviewed']=False;cases.append(b)
        b=copy.deepcopy(self.b);b['independence_attested']=False;cases.append(b)
        b=copy.deepcopy(self.b)
        next(i for i in b['items'] if i['responses'])['responses'][0]['text']='changed';cases.append(b)
        for b in cases:
            with self.assertRaises(ValueError):score(self.m,self.a,b)
    def test_disagreement_and_third_person(self):
        item=next(i for i in self.b['items'] if i['responses'])
        item['responses'][1]['originality']=5
        self.assertEqual(score(self.m,self.a,self.b)['status'],'pending_adjudication')
        d=dict(item_id=item['item_id'],**copy.deepcopy(item['responses'][1]),reason='Synthetic adjudication test')
        judge=dict(adjudicator_id='synthetic_C',decisions=[d])
        self.assertEqual(score(self.m,self.a,self.b,judge)['status'],'human_coded')
        judge['adjudicator_id']='synthetic_A'
        with self.assertRaises(ValueError):score(self.m,self.a,self.b,judge)
        judge['adjudicator_id']='synthetic_C';d['originality']=3.5
        with self.assertRaises(ValueError):score(self.m,self.a,self.b,judge)
    def test_semantic_duplicates_invalid_links(self):
        item=next(i for i in self.a['items'] if i['responses'])
        item['responses'][2]['duplicate_of']=4
        with self.assertRaises(ValueError):score(self.m,self.a,self.b)
    def test_small_rating_differences_averaged(self):
        item=next(i for i in self.b['items'] if i['responses'])
        item['responses'][0]['originality']=3
        self.assertEqual(score(self.m,self.a,self.b)['metrics'][0]['originality'],2.25)

if __name__=='__main__':unittest.main()
