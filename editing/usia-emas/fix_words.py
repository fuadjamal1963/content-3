import json, re
segs = json.load(open('src_large.json'))
ws = []
for s in segs:
    if 'terima kasih kerana menonton' in s['text'].lower(): continue
    seg = [{'w': w['w'].strip(), 's': w['s'], 'e': w['e']} for w in s['words'] if w['w'].strip()]
    if seg: seg[-1]['brk'] = True
    ws += seg
REP = {'ni':'ini','kecauan':'kicauan','kemiraan':'keriangan','bursa':'berusaha','menimpikan':'mengimpikan',
       'benarlah':'binalah','ruangkan':'luangkan','menguruniakan':'mengurniakan','kepadanya':'kepada-Nya',
       'uang':'wang','menjadi':'menjadikan'}
out = []
i = 0
while i < len(ws):
    w = ws[i]; key = re.sub(r'[^\w-]', '', w['w']).lower(); punct = re.sub(r'[\w-]', '', w['w'])
    nk = re.sub(r'[^\w-]', '', ws[i+1]['w']).lower() if i+1 < len(ws) else ''
    if key == 'kota' and nk == 'aman':
        out.append({'w':'keutamaan','s':w['s'],'e':ws[i+1]['e']}); i += 2; continue
    if key == 'mengajar' and w['s'] > 26: w['w'] = 'mengejar' + punct
    elif key == 'lain' and 66 < w['s'] < 68: w['w'] = 'lena' + punct
    elif key == 'tapi' and 59 < w['s'] < 59.6: i += 1; continue
    elif key in REP: w['w'] = REP[key] + punct
    out.append(w); i += 1
# drop "ada di dalam kita" before "Allah berikan" (~148-149.4)
out = [w for w in out if not (147.5 < w['s'] < 149.4 and re.sub(r'[^\w]','',w['w']).lower() in ('ada','di','dalam','kita'))]
for w in out: w['w'] = w['w'].rstrip('.,!?')
json.dump(out, open('words.json','w'), ensure_ascii=False)
print(' '.join(w['w'] for w in out))
print(out[-1])
