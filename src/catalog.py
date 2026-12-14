from kmeta import *
import re
from pathlib import Path
root=Path(__file__).resolve().parent
pos=[47,52,55, 61,64,68, 75,77,85, 89,92,95, 103,106,107,112]
mapping={i:i if i<47 else pos[i-47] if i<=62 else i+54 for i in range(1,116)}
# First edition links continue to work after the 6.4 and A inserts.
def current_page(v):return v+8*(v>40)+8*(v>116)
mapping={key:current_page(shift(v)) for key,v in mapping.items()}
bounds=[(3,6),(7,11),(12,31),(32,34),(35,37),(38,48),(49,51),(52,54)]
bounds += [(i,i+13) for i in range(55,125,14)] 
bounds += [(145,149),(150,153),(154,157),(158,205),(206,210),(211,214),(215,219)]
def where(i):
    if 158<=i<=205:return 17,parent(i)
    if 125<=i<=132:return 0,i-124
    for j,(a,b) in enumerate(bounds,1):
        if a<=i<=b:return j,i-a+1
    return 0,0
def num(i):
    if 158<=i<=205:return sub(i)
    if 42<=i<=48:return f'6.4.{i-41}'
    if 125<=i<=132:return f'A.{i-124}'
    a,b=where(i)
    return f'{a}.{b}' if a else ''
