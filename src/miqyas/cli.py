from __future__ import annotations

import argparse
import sys

from .core import evaluate
from .reporting import load_rows, render_html, write_json, write_sarif


def main(argv=None) -> int:
    p=argparse.ArgumentParser(prog='miqyas', description='Deterministic OCR quality gates with Arabic-aware normalization.')
    p.add_argument('input', help='CSV or JSON with id, reference, prediction columns')
    p.add_argument('--name', default='ocr-evaluation')
    p.add_argument('--cer-threshold', type=float)
    p.add_argument('--wer-threshold', type=float)
    p.add_argument('--no-normalize', action='store_true')
    p.add_argument('--keep-diacritics', action='store_true')
    p.add_argument('--json-out')
    p.add_argument('--html-out')
    p.add_argument('--sarif-out')
    args=p.parse_args(argv)
    result=evaluate(args.name, load_rows(args.input), normalize=not args.no_normalize, strip_diacritics=not args.keep_diacritics, threshold_cer=args.cer_threshold, threshold_wer=args.wer_threshold)
    print(f'{result.name}: samples={len(result.samples)} mean_CER={result.mean_cer:.4f} mean_WER={result.mean_wer:.4f} pass_rate={result.pass_rate:.1%}')
    if args.json_out: write_json(result,args.json_out)
    if args.html_out: render_html(result,args.html_out)
    if args.sarif_out: write_sarif(result,args.sarif_out)
    return 0 if all(s.status=='pass' for s in result.samples) else 1

if __name__=='__main__': sys.exit(main())
