"""склеивает описания звуков в один файл"""
import json, glob, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = {}; V = {}
for f in sorted(glob.glob(W + '/tools/out/m_*.json')):
    j = json.load(open(f)); m = j.get('meta', j) if 'sub' in j else j; S.update({k: ([v['d'], 1] if v['loop'] else [v['d']]) for k, v in m.items()}); V.update(j.get('sub', {}) if 'sub' in j else {})
S = {k: v for k, v in S.items() if os.path.exists(W + '/game/assets/audio/%s.mp3' % k)}
json.dump(dict(s=S, v=V), open(W + '/game/assets/audio/index.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(S), 'звуков,', len(V), 'реплик')
