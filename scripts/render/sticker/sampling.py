#!/usr/bin/env python3
"""Epoxy sampling reel (Sanidhi 10 Dec: 'video on sampling kaise karte hai epoxy ki'), from the real site video."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import build

V = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../assets/1cde3533-194c-4221-aadd-5e4119c4d1af.MP4"))
shots = [
    (V, 0.5, 3.0, 1.0, ("t", "Epoxy ka <em>sampling</em> kaise hota hai?", "SITE PE · LIVE")),
    (V, 18, 2.8, 1.25, ("t", "Ek <em>tile</em> ka sample rakho", "STEP 1")),
    (V, 82, 2.8, 1.25, ("t", "Epoxy ka pack kholo, <em>thoda</em> nikaalo", "STEP 2")),
    (V, 146, 3.0, 1.35, ("t", "Tile pe <em>sample</em> lagao", "STEP 3")),
    (V, 172, 2.8, 1.15, ("t", "Malik aur contractor <em>saath</em> dekhein", "STEP 4")),
    (V, 447, 3.0, 1.0, ("t", "Pasand aaye, toh <em>joint</em> mein bharo", "STEP 5")),
    (V, 576, 3.0, 1.0, ("t", "Sponge se <em>saaf</em> karo", "STEP 6")),
    (V, 531, 2.6, 1.0, ("t", "Ab <em>result</em> dekho", "")),
    (V, 541, 3.2, 1.0, ("share", "Apne contractor ko <em>bhejo</em>", "")),
]
print(build("sampling_v1", shots, "Aapki site pe <em>sampling</em> hoti hai?", ["Haan, hamesha", "Pehli baar dekha"]))
