"""Fresh content is mathematically correct and reachable through real routes.

Interpretation is explicitly stubbed here to isolate bank selection/progression;
language-model or speech validity is evaluated by separate tests.
"""
import json
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

import app as module
from engine import answer_key
from planning.build_practice import build


@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setattr(module,'DB',str(tmp_path/'practice.sqlite3'))
    module.LIMITS.clear()
    async def interpretation(text,item,selected):
        return {'answer':selected,'reason_tag':'valid','evidence_quote':text,
                'ambiguous':False,'request_help':False,'out_of_scope':False,'provider':'test-stub'}
    monkeypatch.setattr(module,'interpretation',interpretation)
    with TestClient(module.app) as client:yield client


def create(client,objective,practice=0):
    response=client.post('/api/sessions',json={'objective':objective,'language':'en','practice_set':practice})
    assert response.status_code==200,response.text
    state=response.json()
    return state,{'Authorization':'Bearer '+state['token']}


def submit(client,state,headers,answer=None):
    sid=state['id'];item=module.BY_ID[state['item']['id']]
    chosen=answer_key(item) if answer is None else answer
    draft=client.post('/api/sessions/'+sid+'/interpretations',headers=headers,
                      json={'text':'This is an explained response in a route-selection test.',
                            'selected_answer':chosen,'revision':state['revision']})
    assert draft.status_code==200,draft.text
    response=client.post('/api/sessions/'+sid+'/answers',headers=headers,
                         json={'draft_id':draft.json()['draft_id'],'event_id':uuid4().hex,'revision':state['revision']})
    assert response.status_code==200,response.text
    return {**response.json(),'id':sid,'token':state['token']}


def action(client,state,headers,name):
    response=client.post('/api/sessions/'+state['id']+'/'+name,headers=headers,json={'revision':state['revision']})
    assert response.status_code==200,response.text
    return {**response.json(),'id':state['id'],'token':state['token']}


def test_original_bank_and_generator_stay_unchanged():
    assert len(module.BANK)==24
    assert len(module.PRACTICE_BANK)==54
    assert len(module.ALL_BANK)==78
    source=json.loads((Path(__file__).resolve().parents[1]/'planning/practice_bank.json').read_text(encoding='utf-8'))
    assert source==build()


def test_new_authored_keys_match_independent_exact_math():
    assert len({item['id'] for item in module.ALL_BANK})==78
    for item in module.PRACTICE_BANK:
        assert answer_key(item)==item['expected'],item['id']
        assert item['prompt_en'] and item['prompt_hi'] and item['speech_hi']


@pytest.mark.parametrize('objective',['U','P','W'])
@pytest.mark.parametrize('practice',[0,1,2,3])
def test_every_set_completes_without_crossing_question_pools(client,objective,practice):
    state,headers=create(client,objective,practice)
    assert state['item']['id']==f'{objective}{practice}1'
    assert state['practice_set']==practice
    seen=[]
    for _ in range(3):
        item=state['item']
        assert item.get('practice_set',0)==practice
        assert 'expected' not in item
        seen.append(item['id'])
        state=submit(client,state,headers)
    assert state['phase']=='evidence'
    assert state['evidence']['status']=='independent_checks_passed'
    assert state['evidence']['correct']==2
    assert len(set(seen))==3
    assert all(e['expected_answer'] is not None for e in state['evidence']['events'])


@pytest.mark.parametrize('objective',['U','P','W'])
def test_new_set_help_retry_uses_two_other_transfer_items(client,objective):
    state,headers=create(client,objective,2)
    state=submit(client,state,headers)
    first=state['item']['id']
    state=submit(client,state,headers)
    second=state['item']['id']
    state=action(client,state,headers,'help')
    assert state['phase']=='repair' and state['item']['id']==objective+'03'
    state=action(client,state,headers,'continue')
    assert state['item']['id'] not in [first,second]
    state=submit(client,state,headers)
    assert state['item']['id'] not in [first,second]
    state=submit(client,state,headers)
    assert state['phase']=='evidence' and state['evidence']['status']=='independent_checks_passed'


@pytest.mark.parametrize('objective',['U','P','W'])
def test_wrong_initial_answer_reaches_matching_set_probe(client,objective):
    state,headers=create(client,objective,3)
    state=submit(client,state,headers,answer='0/1' if objective=='P' else 'eq')
    assert state['phase']=='probe' and state['item']['id']==f'{objective}32'


def test_original_demo_is_default_and_bad_set_is_rejected(client):
    state=client.post('/api/sessions',json={'objective':'U'}).json()
    assert state['practice_set']==0 and state['item']['id']=='U01'
    assert client.post('/api/sessions',json={'objective':'U','practice_set':4}).status_code==422
    health=client.get('/api/health').json()
    assert health['question_count']==78
    assert [s['id'] for s in health['practice_sets']]==[0,1,2,3]
