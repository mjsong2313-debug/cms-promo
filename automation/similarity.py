#!/usr/bin/env python3
"""네이버 뉴스제휴위 '유사도 높은 기사' 기준 모의 측정.
기준(2026.2 규정): 먼저 송고된 기사와 문장 단위 비교, 유사도 90% 이상인 문장이 전체의 60% 이상이면 자체기사 제외.
여기서는 문자 3-gram 자카드로 근사(네이버는 BERT 사용 → 실제보다 보수적이지 않을 수 있어 안전 여유 둠: 경고선 40%).
사용: python automation/similarity.py 원문.txt 새기사.txt   → 겹침 문장 비율 출력, 40% 초과 시 종료코드 1"""
import re, sys
def sents(t): return [s.strip() for s in re.split(r'(?<=[.!?다])\s+|\n+', t) if len(s.strip()) > 8]
def grams(s, n=3):
    s = re.sub(r'\s+', '', s); return {s[i:i+n] for i in range(max(1, len(s)-n+1))}
def sim(a, b):
    A, B = grams(a), grams(b); return len(A & B) / len(A | B) if A | B else 0
def overlap_ratio(src, new, th=0.9):
    S, N = sents(src), sents(new)
    if not N: return 1.0
    hit = sum(1 for n in N if max((sim(n, s) for s in S), default=0) >= th)
    return hit / len(N)
if __name__ == '__main__':
    r = overlap_ratio(open(sys.argv[1], encoding='utf8').read(), open(sys.argv[2], encoding='utf8').read())
    print(f'유사 문장 비율 {r:.0%} (네이버 제외선 60%, 우리 경고선 40%)'); sys.exit(1 if r > 0.4 else 0)
