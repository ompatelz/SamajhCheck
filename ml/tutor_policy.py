"""Safe JSON/NPZ advisory inference, with no pickle or executable model loading."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import unicodedata

import numpy as np

ROOT=Path(__file__).resolve().parent
DISCLAIMER=("Experimental English MathDial tutor-move suggestion. Not a correctness, "
            "mastery, safety or Hinglish assessment. The application does not use this model to grade answers.")


def context_text(question,student):
    return f"question: {question.strip()}\nstudent: {student.strip()}"


def tokenize(text):
    text=''.join(c for c in unicodedata.normalize('NFKD',text.lower()) if not unicodedata.combining(c))
    return re.findall(r'(?u)\b\w\w+\b',text)


def feature_counts(text,vocabulary):
    words=tokenize(text)
    counts=Counter(words)
    counts.update(' '.join(words[i:i+2]) for i in range(len(words)-1))
    return {vocabulary[token]:count for token,count in counts.items() if token in vocabulary}


class TutorPolicy:
    def __init__(self,model_dir=None):
        folder=Path(model_dir or ROOT/'model')
        config=json.loads((folder/'vectorizer.json').read_text(encoding='utf-8'))
        self.vocabulary=config['vocabulary']
        self.labels=config['labels']
        with np.load(folder/'weights.npz',allow_pickle=False) as data:
            self.idf=data['idf'].astype(np.float64)
            self.weights=data['weights'].astype(np.float64)
            self.intercept=data['intercept'].astype(np.float64)
        if self.weights.shape!=(len(self.labels),len(self.vocabulary)) or self.idf.shape!=(len(self.vocabulary),):
            raise ValueError('Incompatible model dimensions')

    def predict(self,question,student):
        if not question.strip() or not student.strip():
            raise ValueError('Supply both a question and a preceding student response')
        counts=feature_counts(context_text(question,student),self.vocabulary)
        if not counts:
            return {'suggested_move':None,'probabilities':{},'status':'no_known_features','disclaimer':DISCLAIMER}
        indices=np.fromiter(counts.keys(),dtype=np.int64)
        values=(1+np.log(np.fromiter(counts.values(),dtype=np.float64)))*self.idf[indices]
        norm=np.linalg.norm(values)
        if norm:values/=norm
        scores=self.weights[:,indices]@values+self.intercept
        probabilities=np.exp(scores-scores.max());probabilities/=probabilities.sum()
        return {'suggested_move':self.labels[int(probabilities.argmax())],
                'probabilities':{label:round(float(p),6) for label,p in zip(self.labels,probabilities)},
                'status':'experimental_advisory','disclaimer':DISCLAIMER}


def main():
    parser=argparse.ArgumentParser(description=DISCLAIMER)
    parser.add_argument('--question',required=True)
    parser.add_argument('--student',required=True)
    parser.add_argument('--model-dir')
    args=parser.parse_args()
    print(json.dumps(TutorPolicy(args.model_dir).predict(args.question,args.student),indent=2,ensure_ascii=False))


if __name__=='__main__':main()
