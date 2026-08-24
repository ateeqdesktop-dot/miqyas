from miqyas import evaluate, normalize_arabic
from miqyas.reporting import to_sarif


def test_arabic_normalization_is_deterministic():
    assert normalize_arabic('  السَّلامُ ــ ١٢٣\n') == 'السلام 123'

def test_evaluation_reports_cer_and_wer():
    result=evaluate('demo',[{'id':'a','reference':'مرحبا بالعالم','prediction':'مرحبا بالعالم'},{'id':'b','reference':'كتاب جديد','prediction':'كتاب قديم'}])
    assert result.samples[0].cer == 0
    assert result.samples[1].cer > 0
    assert result.mean_wer > 0

def test_threshold_marks_sample_failed_and_sarif_is_valid():
    result=evaluate('gate',[{'id':'bad','reference':'النص الصحيح','prediction':'نص مختلف'}], threshold_cer=0.1)
    assert result.samples[0].status == 'fail'
    sarif=to_sarif(result)
    assert sarif['version']=='2.1.0'
    assert sarif['runs'][0]['results'][0]['ruleId']=='ocr-cer-threshold'

def test_arabic_error_tags_include_segmentation():
    result=evaluate('tags',[{'id':'x','reference':'مرحبا بالعالم','prediction':'مرحبا'}])
    assert 'segmentation' in result.samples[0].error_tags
