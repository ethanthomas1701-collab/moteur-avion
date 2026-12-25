import numpy as np
import pandas as pd
import pytest

from moteur import donnees, evaluation, explication, incertitude, variables


def faux_parc(durees=(40, 60)):
    lignes = []
    for m, duree in enumerate(durees, start=1):
        for vol in range(1, duree + 1):
            lignes.append([m, vol, 0.0, 0.0, 100.0] + [1.0] * 20 + [float(vol)])
    return pd.DataFrame(lignes, columns=donnees.COLONNES)


def test_vols_restants_finit_a_zero_et_plafonne():
    rul = variables.vols_restants(faux_parc((200,)))
    assert rul.iloc[-1] == 0 and rul.iloc[0] == variables.PLAFOND


def test_controle_refuse_un_vol_manquant():
    with pytest.raises(ValueError):
        donnees.controler(faux_parc().drop(index=3))


def test_capteurs_constants_ecartes():
    assert variables.Normaliseur(1).fit(faux_parc()).capteurs == ["s21"]


def test_variables_ne_regardent_pas_le_futur():
    parc = faux_parc()
    norm = variables.Normaliseur(1).fit(parc)
    complet = variables.resumer(norm.transform(parc))
    coupe = variables.resumer(norm.transform(parc[parc["vol"] <= 20]))
    pd.testing.assert_frame_equal(complet.loc[coupe.index], coupe)


def test_un_moteur_jamais_des_deux_cotes():
    moteurs = faux_parc((10,) * 12)["moteur"]
    for appr, val in evaluation.plis(moteurs):
        assert not set(moteurs.iloc[appr]) & set(moteurs.iloc[val])


def test_score_nasa_punit_plus_le_retard():
    assert evaluation.score_nasa([50], [60]) > evaluation.score_nasa([50], [40]) > 0
    assert evaluation.score_nasa([50], [50]) == 0
    assert np.isclose(evaluation.rmse([0, 0], [3, 4]), np.sqrt(12.5))


def test_fenetres_finissent_au_vol_courant():
    pytest.importorskip("torch")
    from moteur import reseau
    parc = faux_parc((40,))
    x = reseau.fenetres(parc[["moteur", "vol", "s21"]])
    assert x.shape == (40, 1, 30) and x[9, 0, -1] == 10 and x[9, 0, 0] == 1


def test_fourchette_couvre_la_part_annoncee():
    rng = np.random.default_rng(0)
    vrai = rng.normal(60, 10, 2000)
    bas, haut = np.full(2000, 55.0), np.full(2000, 65.0)
    marge = incertitude.correction(bas, haut, vrai)
    couvert = incertitude.mesurer(vrai, bas - marge, haut + marge)["couverture"]
    assert 0.79 < couvert < 0.82


def test_contributions_regroupees_par_capteur():
    g = explication.regrouper(np.array([[1.0, 2.0, 3.0, 4.0]]), ["vol", "s2", "s2_moy", "s2_pente"])
    assert g.loc[0, "age"] == 1 and g.loc[0, "s2"] == 9


def test_capteur_fige_garde_sa_premiere_mesure():
    from moteur import robustesse
    assert robustesse.figer(faux_parc(), "s21")["s21"].eq(1.0).all()


def parc_mesure(valeurs, moteur=1, reglage=0.0):
    """Un moteur dont le capteur s21 prend les valeurs données."""
    parc = faux_parc((len(valeurs),))
    parc["moteur"], parc["s21"], parc["reglage_1"] = moteur, [float(v) for v in valeurs], reglage
    return parc


def test_capteur_bloque_signale_seulement_au_dela_du_jamais_vu():
    from moteur.surveillance import Surveillant
    garde = Surveillant(1).fit(parc_mesure([1, 2, 2, 2, 3, 4]))  # au plus 3 fois de suite
    alarme = garde.bloques(parc_mesure([5, 7, 7, 7, 7, 8]))["s21"]
    assert alarme.tolist() == [False, False, False, False, True, False]


def test_blocage_ne_passe_pas_d_un_moteur_au_suivant():
    from moteur.surveillance import Surveillant
    garde = Surveillant(1).fit(parc_mesure([1, 2, 2, 3]))
    deux = pd.concat([parc_mesure([5, 9]), parc_mesure([9, 9], moteur=2)], ignore_index=True)
    assert not garde.bloques(deux)["s21"].any()


def test_conditions_de_vol_jamais_vues():
    from moteur.surveillance import Surveillant
    garde = Surveillant(1).fit(parc_mesure([1, 2, 3], reglage=0.0))
    assert not garde.inconnues(parc_mesure([1, 2], reglage=0.0)).any()
    assert garde.inconnues(parc_mesure([1, 2], reglage=35.0)).all()
