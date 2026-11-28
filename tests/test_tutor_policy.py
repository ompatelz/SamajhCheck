"""Optional training/inference checks; skip cleanly in the lightweight app CI."""
import json
from io import BytesIO
from pathlib import Path

import pytest

np=pytest.importorskip('numpy')
pytest.importorskip('sklearn')
from ml.train import deduplicate, extract_examples, fetch_sources, leakage_safe_split
from ml.tutor_policy import TutorPolicy, context_text, feature_counts


def test_extraction_never_includes_future_teacher_text_or_other_annotations():
    rows=[{'qid':1,'question':'A problem','ground_truth':'HIDDEN_SOLUTION','teacher_described_confusion':'HIDDEN_CONFUSION',
           'conversation':'Teacher: (generic)Hi|EOM|Student: I got seven.|EOM|Teacher: (probing)FUTURE_SECRET_TOKEN|EOM|Teacher: (telling)ANOTHER_SECRET'}]
    examples,_=extract_examples(rows)
    assert len(examples)==1 and examples[0]['label']=='probing'
    features=context_text(examples[0]['question'],examples[0]['student'])
    assert 'I got seven.' in features
    assert all(secret not in features for secret in ['FUTURE_SECRET_TOKEN','ANOTHER_SECRET','HIDDEN_SOLUTION','HIDDEN_CONFUSION'])


def test_named_simulated_student_is_recognised():
    examples,_=extract_examples([{'qid':2,'question':'Q','conversation':'Steven: I got 3.|EOM|Teacher: (focus)Look again.'}])
    assert len(examples)==1 and examples[0]['student']=='I got 3.'


def test_conflicting_duplicate_context_is_removed():
    rows=[{'context_hash':'x','label':'focus'},{'context_hash':'x','label':'probing'},{'context_hash':'y','label':'focus'},{'context_hash':'y','label':'focus'}]
    kept,audit=deduplicate(rows)
    assert len(kept)==1 and audit['conflicting_context_examples_removed']==2
    assert audit['duplicate_examples_removed']==1


def test_split_excludes_question_qid_and_context_overlap():
    test=[{'qid':'1','question_hash':'Q','context_hash':'C'}]
    train=[{'qid':'1','question_hash':'A','context_hash':'A'}, {'qid':'2','question_hash':'Q','context_hash':'B'},
           {'qid':'3','question_hash':'B','context_hash':'C'}, {'qid':'4','question_hash':'D','context_hash':'D'}]
    kept,audit=leakage_safe_split(train,test)
    assert kept==[train[-1]] and audit['official_train_examples_removed_for_test_overlap']==3


def test_safe_trained_artifact_loads_and_predicts_advisory():
    result=TutorPolicy().predict('Which is larger, one sixth or one eighth?','I think one eighth because eight is bigger.')
    assert result['suggested_move'] in {'focus','generic','probing','telling'}
    assert abs(sum(result['probabilities'].values())-1)<0.00001
    assert 'not' in result['disclaimer'].lower()


def test_empty_inputs_do_not_generate_advice():
    with pytest.raises(ValueError):TutorPolicy().predict('', 'Hello')


def test_training_report_discloses_baseline_loss_and_zero_overlap():
    report=json.loads((Path(__file__).resolve().parents[1]/'ml/metrics.json').read_text())
    assert report['test_metrics']['accuracy']<report['majority_baseline']['accuracy']
    assert report['test_metrics']['macro_f1']>report['majority_baseline']['macro_f1']
    assert report['split_audit']['qid_overlap_after_filter']==0
    assert report['safe_export_prediction_checks']==50


def test_no_pickle_arrays_in_export():
    path=Path(__file__).resolve().parents[1]/'ml/model/weights.npz'
    with np.load(path,allow_pickle=False) as arrays:
        assert set(arrays.files)=={'weights','intercept','idf'}
        assert all(arrays[key].dtype.kind=='f' for key in arrays.files)


def test_unverified_or_tampered_cache_is_not_silently_attributed(tmp_path,monkeypatch):
    revision='a'*40
    source={'README.md':b'card','train.jsonl':b'train-data','test.jsonl':b'test-data'}
    calls=[]
    def download(url,timeout):
        calls.append(url)
        return BytesIO(source[url.rsplit('/',1)[-1]])
    monkeypatch.setattr('ml.train.urllib.request.urlopen',download)
    (tmp_path/'train.jsonl').write_bytes(b'unverified-old-revision')
    manifest=fetch_sources(revision,tmp_path)
    assert len(calls)==3 and manifest['revision']==revision
    assert (tmp_path/'train.jsonl').read_bytes()==source['train.jsonl']
    (tmp_path/'train.jsonl').write_bytes(b'tampered')
    calls.clear()
    fetch_sources(revision,tmp_path)
    assert len(calls)==1 and calls[0].endswith('/'+revision+'/train.jsonl')
    assert (tmp_path/'train.jsonl').read_bytes()==source['train.jsonl']
