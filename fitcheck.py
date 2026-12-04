import sys, pymupdf as fitz
def check(path):
    bad = []
    for pno, page in enumerate(fitz.open(path), 1):
        sp = [s for b in page.get_text('dict')['blocks'] for l in b.get('lines', []) for s in l['spans']
              if s['bbox'][1] < 812 and s['text'].strip()]
        R = [s['bbox'] for s in sp]
        for i in range(len(R)):
            for j in range(i + 1, len(R)):
                a, b = R[i], R[j]
                if min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 1.5:
                    bad.append((pno, 'overlap', sp[i]['text'][:25], sp[j]['text'][:25]))
        for s in sp:
            if s['bbox'][3] > 786: bad.append((pno, 'onder 786', s['text'][:25]))
            if s['bbox'][2] > 564.3: bad.append((pno, 'rechts 564,3', s['text'][:25]))
            if s['size'] < 4.9: bad.append((pno, 'font < 5', s['text'][:25]))
    return bad
if __name__ == '__main__':
    r = check(sys.argv[1])
    print(f'OK - 0 problemen, {len(fitz.open(sys.argv[1]))} paginas') if not r else [print(x) for x in r]
