#!/usr/bin/env python3
"""Made at GoMax factory reel v2 in the sticker design (real clips Sanidhi added 10 Dec)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import build

A = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../assets"))
f = lambda n: f"{A}/IMG_{n}.MOV"
shots = [
    (f(9652), 0.4, 2.4, 1.0, ("t", "Aapki site tak pahunchne se <em>pehle…</em>", "MADE AT GOMAX")),
    (f(9658), 0.8, 2.2, 1.0, ("t", "Har bag, <em>dhyaan</em> se tayyar", "")),
    (f(9661), 0.0, 1.6, 1.0, ("t", "Har bag, <em>pakka</em> sila", "")),
    (f(9662), 0.0, 1.7, 1.0, ("t", "Har bag, <em>pakka</em> sila", "")),
    (f(9660), 0.3, 2.8, 1.0, ("t", "P10 · P40 · P100: <em>yahin</em> bante hain", "")),
    (f(9656), 0.0, 2.4, 1.0, None),
    (f(9664), 2.0, 3.2, 1.0, ("t", "…phir seedha <em>aapki site</em> tak", "")),
    (f(9666), 5.5, 3.2, 1.0, ("share", "Dealer bhai ko <em>bhejo</em>", "")),
]
print(build("factory_v2", shots, "Aapki site pe <em>kaunsa</em> bag lagta hai?", ["P10", "P40", "P100"], hdr=True))
