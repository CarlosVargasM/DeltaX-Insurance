"""Pair two independent VB-Audio virtual cables for meeting applications."""
import re

def meeting_profile(devices, microphone_id=None, speaker_id=None):
    def cable(d):
        return re.search(r'\bcable(?:[- ]([a-d]))?\s+(input|output)\b', d['name'], re.I)
    pairs = {}
    for d in devices:
        m = cable(d)
        if not m:
            continue
        key = (d['host'], (m.group(1) or '').upper())
        side = m.group(2).lower()
        if (side == 'input' and d['output']) or (side == 'output' and d['input']):
            pairs.setdefault(key, {})[side] = d
    complete = [(k,p) for k,p in pairs.items() if len(p)==2]
    complete.sort(key=lambda item: ('wasapi' not in item[0][0].lower(), item[0]))
    for key, outgoing in complete:
        for other, incoming in complete:
            if key[0]!=other[0] or key[1]==other[1]:
                continue
            physical = [d for d in devices if d['host']==key[0] and not cable(d) and 'virtual' not in d['name'].lower()]
            mic = next((d for d in physical if d['input'] and (microphone_id is None or d['id']==microphone_id)),None)
            speaker = next((d for d in physical if d['output'] and (speaker_id is None or d['id']==speaker_id)),None)
            if mic and speaker:
                return {'ids':[mic['id'],incoming['output']['id'],outgoing['input']['id'],speaker['id']], 'mic':outgoing['output']['name'], 'speaker':incoming['input']['name']}
    return None
