"""Original bilingual presentation copy; mathematical bank stays versioned separately."""
NUM={1:'एक',2:'दो',3:'तीन',4:'चार',5:'पाँच',6:'छह',7:'सात',8:'आठ',9:'नौ'}


def spoken_fraction(value):
    n,d=map(int,value.split('/'))
    return f'{NUM.get(n,str(n))} बटा {NUM.get(d,str(d))}'


def enrich(item):
    if item['kind']=='compare_number':
        item['prompt_hi']=f"{item['left']} और {item['right']} में कौन बड़ा है, या दोनों बराबर हैं? अपना कारण बताओ।"
        item['speech_hi']=f"{spoken_fraction(item['left'])} और {spoken_fraction(item['right'])} में कौन बड़ा है, या दोनों बराबर हैं? अपना कारण बताओ।"
        item['speech_en']=f"Compare {item['left'].replace('/',' over ')} and {item['right'].replace('/',' over ')}. Which is larger, or are they equal? Explain why."
    elif item['kind']=='selected_fraction':
        item['prompt_hi']='चुना हुआ हिस्सा पूरे आयत का कितना भाग है? छोटे इकाई वर्ग गिनकर अपना कारण बताओ।'
        item['speech_hi']=item['prompt_hi']
        item['speech_en']=item['prompt_en']
    elif item['whole_left'] is None or item['whole_right'] is None:
        item['prompt_hi']='एक रोटी का आधा और दूसरी रोटी का एक-तिहाई हिस्सा है। पूरी रोटियों का वज़न नहीं दिया है। क्या तय कर सकते हो कि किस हिस्से का वज़न ज़्यादा है? अपना कारण बताओ।'
        item['speech_hi']=item['prompt_hi']
        item['speech_en']=item['prompt_en']
    else:
        item['prompt_hi']=f"{item['whole_left']} ग्राम की रोटी के {item['left']} हिस्से और {item['whole_right']} ग्राम की रोटी के {item['right']} हिस्से में किसका वज़न ज़्यादा है, या बराबर है? अपना कारण बताओ।"
        item['speech_hi']=f"{item['whole_left']} ग्राम की रोटी के {spoken_fraction(item['left'])} हिस्से और {item['whole_right']} ग्राम की रोटी के {spoken_fraction(item['right'])} हिस्से में किसका वज़न ज़्यादा है, या बराबर है? अपना कारण बताओ।"
        item['speech_en']=item['prompt_en'].replace(item['left'],item['left'].replace('/',' over ')).replace(item['right'],item['right'].replace('/',' over '))
    return item
