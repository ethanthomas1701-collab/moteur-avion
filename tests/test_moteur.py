import numpy as np
import pandas as pd
import pytest

from moteur import donnees, evaluation, variables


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
