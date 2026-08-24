from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .core import EvaluationResult


def load_rows(path: str | Path) -> list[dict[str, str]]:
    p=Path(path)
    if p.suffix.lower()=='.json':
        data=json.loads(p.read_text(encoding='utf-8'))
        return data['samples'] if isinstance(data,dict) and 'samples' in data else data
    with p.open(newline='', encoding='utf-8') as f:
        return [{k: str(v) for k,v in row.items()} for row in csv.DictReader(f)]

def write_json(result: EvaluationResult, path: str | Path) -> None:
    Path(path).write_text(json.dumps(result.to_dict(), ensure_ascii=False, indent=2), encoding='utf-8')

def to_sarif(result: EvaluationResult) -> dict[str, Any]:
    rules=[{'id':'ocr-cer-threshold','shortDescription':{'text':'Character error rate exceeds threshold'}},{'id':'ocr-wer-threshold','shortDescription':{'text':'Word error rate exceeds threshold'}}]
    results=[]
    for s in result.samples:
        if s.status=='fail':
            results.append({'ruleId':'ocr-cer-threshold' if result.threshold_cer is not None and s.cer>result.threshold_cer else 'ocr-wer-threshold','level':'error','message':{'text':f'{s.sample_id}: CER={s.cer:.4f}, WER={s.wer:.4f}; tags={",".join(s.error_tags) or "none"}'},'locations':[{'logicalLocations':[{'fullyQualifiedName':s.sample_id}]}]})
    return {'version':'2.1.0','$schema':'https://json.schemastore.org/sarif-2.1.0.json','runs':[{'tool':{'driver':{'name':'miqyas','informationUri':'https://github.com/ateeqdesktop-dot/miqyas','rules':rules}},'results':results}]}

def write_sarif(result: EvaluationResult, path: str | Path) -> None:
    Path(path).write_text(json.dumps(to_sarif(result), ensure_ascii=False, indent=2), encoding='utf-8')

def render_html(result: EvaluationResult, path: str | Path) -> None:
    rows=''.join(f'<tr><td>{s.sample_id}</td><td>{s.cer:.4f}</td><td>{s.wer:.4f}</td><td class="{s.status}">{s.status}</td><td>{", ".join(s.error_tags) or "—"}</td></tr>' for s in result.samples)
    html=f'''<!doctype html><meta charset="utf-8"><title>Miqyas report — {result.name}</title><style>body{{font:16px system-ui;max-width:1100px;margin:40px auto;padding:0 20px;color:#18212f}}table{{border-collapse:collapse;width:100%}}td,th{{padding:10px;border-bottom:1px solid #ddd;text-align:left}}.pass{{color:#087443}}.fail{{color:#b42318}}</style><h1>Miqyas report</h1><p><b>{result.name}</b> · samples={len(result.samples)} · mean CER={result.mean_cer:.4f} · mean WER={result.mean_wer:.4f} · pass rate={result.pass_rate:.1%}</p><table><thead><tr><th>Sample</th><th>CER</th><th>WER</th><th>Status</th><th>Error tags</th></tr></thead><tbody>{rows}</tbody></table>'''
    Path(path).write_text(html, encoding='utf-8')
