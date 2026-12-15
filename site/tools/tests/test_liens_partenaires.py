# -*- coding: utf-8 -*-
import aide

ATTENDU = {
    'agaru-ultra.html': ('agaru-ultra', 'agaru-ultra'),
    'agaru-smart.html': ('agaru-smart', 'agaru-smart'),
    'circular-210-super.html': ('circular-210-super', 'circular-210-super'),
    'e-scooter-360.html': ('escooter-360', 'augment-360'),
}


def test_bouton_partenaire_des_fiches_porte_marque_et_produit():
    aide.run('pages_produits.py')
    aide.run('set_domain.py')
    for page, (produit, chemin) in ATTENDU.items():
        h = aide.lire(aide.SITE + page)
        assert ('href="https://www.awin1.com/cread.php?awinmid=131358&amp;awinaffid=3099440&amp;ued=https%%3A%%2F%%2Faugment.eco%%2Ffr-fr%%2F%s%%2F&amp;platform=pl" '
                'target="_blank" rel="sponsored noopener" title="Lien partenaire" data-marque="augment" data-produit="%s"') % (chemin, produit) in h, page
