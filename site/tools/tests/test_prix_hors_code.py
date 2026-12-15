# -*- coding: utf-8 -*-
"""Aucun prix ne doit être écrit en dur dans set_domain.py : il est relu dans le relevé ou le flux."""
import re
import aide


def test_set_domain_sans_prix_en_dur():
    src = aide.lire(aide.TOOLS + 'set_domain.py')
    assert not re.search(r"'(399|549|1990|9\.95)'", src)
    assert not re.search(r'\d+,\d\d €/mois', src)
    assert 'schema.org/InStock\', \'seller\'' not in src
