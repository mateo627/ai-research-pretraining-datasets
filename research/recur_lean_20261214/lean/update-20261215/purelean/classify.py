from pure_class import classify,subject
from pure_focus import input_span,refine
from pure_key import DECL
def classify_record(record):
    text=record['text'] if record.get('text')is not None else record['statement']+record['proof']
    view=input_span(text,DECL)
    return refine(*subject(classify(view)),view)
