#!/usr/bin/env python3
"""Rakit semua contoh SVG (contoh-svg/*.html) menjadi contoh-svg/index.html bergaya style.css, untuk dilihat di browser.
   python3 contoh-svg/pratinjau.py"""
import glob, os
D = os.path.dirname(os.path.abspath(__file__))
css = open(os.path.join(D, '..', 'style.css'), encoding='utf-8').read()
parts = []
for f in sorted(glob.glob(os.path.join(D, '[0-9][0-9]-*.html'))):
    parts.append(f'<h2 class="part-h">{os.path.basename(f)}</h2>' + open(f, encoding='utf-8').read())
html = ('<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Contoh SVG</title>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Scheherazade+New:wght@400;700&family=Figtree:wght@400;500;600;700&display=swap">'
        f'<style>{css}\nbody{{padding:24px}} .wrap{{max-width:820px;margin:0 auto}}</style></head><body><div class="wrap">'
        + ''.join(parts) + '</div></body></html>')
open(os.path.join(D, 'index.html'), 'w', encoding='utf-8').write(html)
print('tulis contoh-svg/index.html,', len(parts), 'contoh')
