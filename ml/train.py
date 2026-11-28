"""Bounded CPU training on official MathDial, with question-disjoint evaluation.

Features contain only the question and immediately preceding student turn.
Teacher text/acts are target-only, never input features.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import time
import urllib.request

# Bound native BLAS threading before NumPy/scikit-learn imports.
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ.setdefault(name,'2')
import numpy as np
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from ml.tutor_policy import TutorPolicy, context_text

ROOT=Path(__file__).resolve().parent
ALLOWED_ACTS={'focus','probing','telling','generic'}
SEED=20261128
PINNED_SHA256={
    'acc3878459e0bd8c04ab840056572f0b8b1abe1f':{
        'README.md':'c63e86fd95d4e1fd60cccd78226a27d9e787ad91ed037b353d8e3083a0e5eaeb',
        'train.jsonl':'d6135869c02dccf8d14756fa2f0367c5352922bb263ec22dc0eeace4da815d43',
        'test.jsonl':'3ec54ee8ab921dc6191bf5e2ee766d4e7916b4264394eb17a6be9b3fe486e50b',
    }
}


def normalized(text):return re.sub(r'\s+',' ',text.lower()).strip()


def extract_examples(rows):
    examples=[]; skipped=Counter()
    for row in rows:
        question=str(row.get('question','')).strip()
        if not question:skipped['missing_question']+=1;continue
        previous=None
        for index,turn in enumerate(str(row.get('conversation','')).split('|EOM|')):
            match=re.match(r'\s*([^:]+):\s*(.*)',turn,flags=re.S)
            if not match:previous=None;continue
            speaker,body=match.groups()
            if speaker.strip().lower()=='teacher':
                act_match=re.match(r'\(([^)]+)\)\s*(.*)',body,flags=re.S)
                if not act_match:previous=('teacher',body);skipped['unlabelled_teacher']+=1;continue
                act=act_match[1].strip().lower()
                if act not in ALLOWED_ACTS:previous=('teacher',body);skipped['unsupported_act']+=1;continue
                if previous and previous[0]=='student' and previous[1].strip():
                    student=previous[1].strip()
                    examples.append({'qid':str(row['qid']),'question':question,'student':student,'label':act,
                                     'question_hash':hashlib.sha256(normalized(question).encode()).hexdigest(),
                                     'context_hash':hashlib.sha256((normalized(question)+'\n'+normalized(student)).encode()).hexdigest(),
                                     'turn_index':index})
                else:skipped['no_immediately_preceding_student']+=1
                previous=('teacher',body)
            else:
                # Some original records use a fictional student name, not "Student".
                previous=('student',body)
    return examples,dict(skipped)


def deduplicate(examples):
    grouped=defaultdict(list)
    for row in examples:grouped[row['context_hash']].append(row)
    retained=[];conflicting=0;duplicates=0
    for group in grouped.values():
        if len({r['label'] for r in group})>1:
            conflicting+=len(group)
        else:
            retained.append(group[0]);duplicates+=len(group)-1
    return retained,{'duplicate_examples_removed':duplicates,'conflicting_context_examples_removed':conflicting}


def leakage_safe_split(train,test):
    # Official test remains held out. Remove training examples sharing qid OR
    # normalized question identity with any official test example.
    test_qids={r['qid'] for r in test};test_questions={r['question_hash'] for r in test}
    test_contexts={r['context_hash'] for r in test}
    filtered=[r for r in train if r['qid'] not in test_qids and r['question_hash'] not in test_questions and r['context_hash'] not in test_contexts]
    assert not ({r['qid'] for r in filtered}&test_qids)
    assert not ({r['question_hash'] for r in filtered}&test_questions)
    assert not ({r['context_hash'] for r in filtered}&test_contexts)
    return filtered,{'official_train_examples_removed_for_test_overlap':len(train)-len(filtered),
                     'qid_overlap_after_filter':0,'question_overlap_after_filter':0,'context_overlap_after_filter':0}


def fetch_sources(revision,data_dir):
    """Fetch only pinned, author-maintained HF files and write checksummed provenance."""
    data_dir.mkdir(parents=True,exist_ok=True)
    prior_path=data_dir/'source-manifest.json'
    prior=json.loads(prior_path.read_text()) if prior_path.exists() else {}
    prior_hashes={f['name']:f['sha256'] for f in prior.get('files',[])} if prior.get('revision')==revision else {}
    manifest={'dataset':'eth-nlped/mathdial','revision':revision,'source':'Hugging Face author repository','files':[]}
    for name in ['README.md','train.jsonl','test.jsonl']:
        url=f'https://huggingface.co/datasets/eth-nlped/mathdial/resolve/{revision}/{name}'
        path=data_dir/name
        expected=PINNED_SHA256.get(revision,{}).get(name) or prior_hashes.get(name)
        cache_verified=path.exists() and expected and hashlib.sha256(path.read_bytes()).hexdigest()==expected
        if not cache_verified:
            with urllib.request.urlopen(url,timeout=30) as response:
                data=response.read()
            path.write_bytes(data)
        data=path.read_bytes()
        digest=hashlib.sha256(data).hexdigest()
        if expected and digest!=expected:
            raise RuntimeError(f'{name} differs from the pinned source checksum; do not train on an unverified cache')
        manifest['files'].append({'name':name,'url':url,'bytes':len(data),'sha256':digest})
    prior_path.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    return manifest


def metrics(truth,pred,labels):
    return {'accuracy':float(accuracy_score(truth,pred)),'macro_f1':float(f1_score(truth,pred,labels=labels,average='macro',zero_division=0)),
            'confusion_matrix':confusion_matrix(truth,pred,labels=labels).tolist(),
            'classification_report':classification_report(truth,pred,labels=labels,output_dict=True,zero_division=0)}


def run(revision):
    started=time.perf_counter();data_dir=ROOT/'data'/revision
    provenance=fetch_sources(revision,data_dir)
    train_rows=[json.loads(s) for s in (data_dir/'train.jsonl').read_text(encoding='utf-8').splitlines() if s.strip()]
    test_rows=[json.loads(s) for s in (data_dir/'test.jsonl').read_text(encoding='utf-8').splitlines() if s.strip()]
    train,train_skip=extract_examples(train_rows);test,test_skip=extract_examples(test_rows)
    train,train_dedup=deduplicate(train);test,test_dedup=deduplicate(test)
    train,overlap=leakage_safe_split(train,test)
    if len(train)<100 or len(test)<50:raise RuntimeError('Too few leakage-safe examples for a meaningful run')
    # No label/target is included in X; future teacher content is never retained.
    X=[context_text(r['question'],r['student']) for r in train];y=[r['label'] for r in train]
    Xt=[context_text(r['question'],r['student']) for r in test];yt=[r['label'] for r in test]
    labels=sorted(set(y))
    vectorizer=TfidfVectorizer(lowercase=True,strip_accents='unicode',ngram_range=(1,2),sublinear_tf=True,min_df=2,max_features=15000)
    matrix=vectorizer.fit_transform(X)
    model=LogisticRegression(C=1.0,class_weight='balanced',max_iter=300,solver='lbfgs',random_state=SEED)
    model.fit(matrix,y)
    predictions=model.predict(vectorizer.transform(Xt))
    majority=Counter(y).most_common(1)[0][0]
    baseline=[majority]*len(yt)
    model_dir=ROOT/'model';model_dir.mkdir(exist_ok=True)
    np.savez_compressed(model_dir/'weights.npz',weights=model.coef_.astype(np.float32),intercept=model.intercept_.astype(np.float32),idf=vectorizer.idf_.astype(np.float32))
    config={'format_version':1,'labels':model.classes_.tolist(),'vocabulary':{k:int(v) for k,v in vectorizer.vocabulary_.items()},
            'preprocessing':{'lowercase':True,'strip_accents':'unicode','token_pattern':r'(?u)\b\w\w+\b','ngram_range':[1,2],'sublinear_tf':True,'norm':'l2'},
            'task':'next observed teacher act from question and immediately preceding student text','not_for':'correctness or Hinglish grading'}
    (model_dir/'vectorizer.json').write_text(json.dumps(config,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    loaded=TutorPolicy(model_dir)
    export_checks=0
    for row in test[:50]:
        p=loaded.predict(row['question'],row['student'])
        expected=model.predict(vectorizer.transform([context_text(row['question'],row['student'])]))[0]
        if p['suggested_move']!=expected:raise AssertionError('Exported predictor differs from trained estimator')
        export_checks+=1
    result={'date':'2026-11-28','task':'experimental advisory next-teacher-act classification','random_seed':SEED,
            'dataset_license':'CC BY 4.0 per pinned current author HF card; see ATTRIBUTION.md',
            'dataset':provenance,'official_rows':{'train':len(train_rows),'test':len(test_rows)},
            'examples':{'train':len(train),'test':len(test)},'labels':labels,'train_label_counts':dict(Counter(y)),'test_label_counts':dict(Counter(yt)),
            'features':'Question + immediately preceding student response only; no teacher text, act, solution/profile or future turn',
            'deduplication':{'train':train_dedup,'test':test_dedup},'skipped_turns':{'train':train_skip,'test':test_skip},'split_audit':overlap,
            'training':{'model':'TF-IDF (word unigrams+bigrams) + balanced multinomial logistic regression','C':1.0,'max_iter':300,'features':len(vectorizer.vocabulary_),'actual_iterations':model.n_iter_.tolist(),'cpu_thread_cap':2,'hyperparameter_search':False},
            'test_metrics':metrics(yt,predictions,labels),'majority_baseline':{'label':majority,**metrics(yt,baseline,labels)},
            'safe_export_prediction_checks':export_checks,'elapsed_seconds':round(time.perf_counter()-started,3),
            'versions':{'numpy':np.__version__,'scikit_learn':sklearn.__version__},
            'limitations':['English dataset with human teachers and LLM-simulated students, not real Hindi/Hinglish pupils','Observed teacher move is not proof of the optimal intervention','Lexical baseline, not a generative tutor or mathematical correctness model','No live app integration; advisory research artifact only','Single official test evaluation; no calibration or target-population validity established']}
    (ROOT/'metrics.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    (ROOT/'data_sources.json').write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['official_rows','examples','labels','test_metrics','majority_baseline','elapsed_seconds']},indent=2),flush=True)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision',required=True,help='Full author HF dataset commit SHA')
    args=parser.parse_args()
    if not re.fullmatch(r'[0-9a-f]{40}',args.revision):parser.error('revision must be a pinned 40-character SHA')
    run(args.revision)


if __name__=='__main__':main()
