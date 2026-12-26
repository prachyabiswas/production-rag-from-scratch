from legalrag.quality import readable_share


def test_readable_share_separates_text_from_noise():
    assert readable_share("The worker must leave for one full year before a new period can begin.") > 0.93
    assert readable_share("cue 8.5.06 T4 OY Se Oo Bnvkead ve sis yeoes. #~ lq,x vt") < 0.6
