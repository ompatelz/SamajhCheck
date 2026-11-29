"""Original bounded practice expansion; preserves the original demo bank.

Run from any directory to regenerate practice_bank.json. Answer keys are
authored explicitly below, and are independently checked against engine math.
"""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
STAGES=['initial','probe','transfer','transfer','transfer','transfer']
SUFFIXES=['1','2','4','5','6','7']

UNIT={
 1:[('1/3','1/7','gt'),('1/8','1/4','lt'),('1/2','1/5','gt'),('1/7','1/4','lt'),('1/3','1/3','eq'),('1/8','1/5','lt')],
 2:[('1/9','1/4','lt'),('1/3','1/8','gt'),('1/7','1/2','lt'),('1/4','1/6','gt'),('1/5','1/5','eq'),('1/6','1/9','gt')],
 3:[('1/5','1/2','lt'),('1/7','1/3','lt'),('1/3','1/9','gt'),('1/6','1/2','lt'),('1/8','1/8','eq'),('1/4','1/9','gt')],
}
AREA={
 1:[([2,1,1],[0],'1/2'),([1,3,2,2],[1],'3/8'),([1,1,1,1,1,1],[0,1],'1/3'),([1,2,3,2],[1,3],'1/2'),([2,3,1,4],[1],'3/10'),([2,2,2,2,2,2],[0,2,4],'1/2')],
 2:[([3,1,2],[0],'1/2'),([1,2,1,4],[1],'1/4'),([1,2,1,2],[1,3],'2/3'),([2,1,3,2],[2],'3/8'),([1,1,1,1,1],[0,2,4],'3/5'),([1,2,3,4],[2],'3/10')],
 3:[([1,1,2,4],[1,2],'3/8'),([4,2,2],[0],'1/2'),([3,3,3],[0,1],'2/3'),([1,2,5,2],[2],'1/2'),([2,4,1,1],[0,3],'3/8'),([1,1,1,1,1,1,1,1],[0,1,2],'3/8')],
}
WHOLES={
 1:[('1/3',120,'1/2',100,'lt'),('1/4',200,'1/5',250,'eq'),('1/2',180,'1/3',150,'gt'),('1/4',120,'1/2',100,'lt'),('1/2',None,'1/3',None,'need_sizes'),('1/6',300,'1/4',200,'eq')],
 2:[('1/4',240,'1/3',120,'gt'),('1/2',80,'1/4',240,'lt'),('1/3',180,'1/2',120,'eq'),('1/5',250,'1/2',80,'gt'),('1/4',160,'1/3',180,'lt'),('1/2',None,'1/3',None,'need_sizes')],
 3:[('1/6',360,'1/2',100,'gt'),('1/3',90,'1/5',150,'eq'),('1/4',200,'1/2',160,'lt'),('1/5',400,'1/4',240,'gt'),('1/2',None,'1/3',None,'need_sizes'),('1/8',400,'1/2',100,'eq')],
}


def build():
    items=[]
    for practice in (1,2,3):
        for index,(left,right,key) in enumerate(UNIT[practice]):
            items.append({'id':f'U{practice}{SUFFIXES[index]}','objective_id':'U','practice_set':practice,'stage':STAGES[index],
                          'kind':'compare_number','left':left,'right':right,'expected':key,
                          'prompt_en':f'Compare {left} and {right}. Which is larger, or are they equal? Explain why.',
                          'visual_rule':'Equal-length unit-fraction strips only during repair. No solved comparison in an independent item.'})
        for index,(areas,selected,key) in enumerate(AREA[practice]):
            items.append({'id':f'P{practice}{SUFFIXES[index]}','objective_id':'P','practice_set':practice,'stage':STAGES[index],
                          'kind':'selected_fraction','areas':areas,'selected':selected,'expected':key,
                          'prompt_en':'What fraction of this rectangle is selected? Explain using the unit-square grid.',
                          'visual_rule':'Use equal-height regions with widths proportional to areas. Outline selected regions and show countable equal unit squares, not the answer.'})
        for index,(left,a,right,b,key) in enumerate(WHOLES[practice]):
            prompt=(f'Compare the mass of {left} of a {a} g roti with {right} of a {b} g roti. Which portion has more mass, or are they equal? Explain.' if a is not None else
                    f'Compare {left} of one roti with {right} of a different roti by mass. Their whole masses are not given. Can you decide which portion has more mass? Explain.')
            items.append({'id':f'W{practice}{SUFFIXES[index]}','objective_id':'W','practice_set':practice,'stage':STAGES[index],
                          'kind':'compare_quantity','left':left,'whole_left':a,'right':right,'whole_right':b,'expected':key,
                          'prompt_en':prompt,'visual_rule':'Keep whole-mass labels visible. Do not imply portion mass by apparent screen size or show solved masses mid-block.'})
    for item in items:
        item['content_version']='1.1-practice'
        item['provenance']='Original prototype practice item; mathematical answer checked in tests; educator/native-speaker review pending.'
    return items


if __name__=='__main__':
    bank=build()
    (ROOT/'practice_bank.json').write_text(json.dumps(bank,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Created {len(bank)} original fresh-practice items across three sets.')
