#!/usr/bin/env python3
import re, math, argparse
from collections import Counter, defaultdict

ALPH="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
FREQ=[0.08167,0.01492,0.02782,0.04253,0.12702,0.02228,0.02015,0.06094,0.06966,0.00153,
      0.00772,0.04025,0.02406,0.06749,0.07507,0.01929,0.00095,0.05987,0.06327,0.09056,
      0.02758,0.00978,0.02360,0.00150,0.01974,0.00074]

def norm(s): return re.sub(r"[^A-Za-z]","",s).upper()

def back(ch,s): return chr(((ord(ch)-65-s)%26)+65)

def chi2(txt): # chi2
    n=len(txt)
    if n==0: return 1e18
    c=Counter(txt)
    return sum(((c.get(ALPH[i],0)-FREQ[i]*n)**2)/(FREQ[i]*n) for i in range(26))

def best_shift(col): # best caesar shift
    best=(1e18,0)
    for sh in range(26):
        sc=chi2("".join(back(ch,sh) for ch in col))
        if sc<best[0]: best=(sc,sh)
    return best[1]

def key_for(ct,p): # key recovery
    return "".join(ALPH[best_shift(ct[i::p])] for i in range(p))

def vdec(ct,key): # vigenere decrypt
    k=len(key)
    return "".join(back(ch, ord(key[i%k])-65) for i,ch in enumerate(ct))

def kasiski(ct,nmin=3,nmax=5,maxk=50): # kasiski factors
    pos=defaultdict(list)
    for n in range(nmin,nmax+1):
        for i in range(len(ct)-n+1):
            pos[ct[i:i+n]].append(i)
    hits=set()
    for ps in pos.values():
        for a,b in zip(ps,ps[1:]):
            d=b-a
            for f in range(2,int(math.isqrt(d))+1):
                if d%f==0:
                    g=d//f
                    if f<=maxk: hits.add(f)
                    if g<=maxk: hits.add(g)
            if 2<=d<=maxk: hits.add(d)
    return hits

def choose(ct,maxp=20,verbose=False):
    cand=sorted((set(range(1,maxp+1)) | kasiski(ct)) - {0})
    best=(1e18,1,"")

    rows=[]
    for p in cand:
        key=key_for(ct,p)
        pt=vdec(ct,key)
        c2=chi2(pt)
        score=c2*p
        rows.append((score,c2,p,key))
        if score<best[0] or (abs(score-best[0])<1e-9 and p<best[1]):
            best=(score,p,key)

    rows.sort()
    if verbose:
        print("kasiski:", sorted(kasiski(ct))[:10])
        print("top scores (score=chi2*p, chi2, period, key):")
        for s,c2,p,k in rows[:10]:
            print(" ", round(s,4), round(c2,4), p, k)

    return best[1], best[2]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--max-period", type=int, default=20)
    ap.add_argument("--period", type=int, default=0)
    ap.add_argument("--verbose", action="store_true")
    a=ap.parse_args()

    ct=norm(open(a.path,"r",encoding="utf-8").read())
    if not ct: raise SystemExit("No letters in file.")

    if a.period>0:
        key=key_for(ct,a.period)
    else:
        p,key=choose(ct,a.max_period,verbose=a.verbose)
        if a.verbose: print("period:", p)

    print("period:", p)
    print("key:", key)

if __name__=="__main__":
    main()