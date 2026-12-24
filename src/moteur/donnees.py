"""Téléchargement, lecture et contrôle des données NASA C-MAPSS."""
import hashlib
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[2]
BRUT = RACINE / "data" / "raw"
RESULTATS = RACINE / "resultats"
URL = "https://data.nasa.gov/docs/legacy/CMAPSSData.zip"
SHA256 = "74bef434a34db25c7bf72e668ea4cd52afe5f2cf8e44367c55a82bfd91a5a34f"
JEUX = ("FD001", "FD002", "FD003", "FD004")
REGLAGES = ["reglage_1", "reglage_2", "reglage_3"]
CAPTEURS = [f"s{i}" for i in range(1, 22)]
COLONNES = ["moteur", "vol", *REGLAGES, *CAPTEURS]


def telecharger() -> None:
    archive = BRUT / "cmapss.zip"
    if not archive.exists():
        BRUT.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL, archive)
    empreinte = hashlib.sha256(archive.read_bytes()).hexdigest()
    if empreinte != SHA256:
        raise ValueError(f"Archive différente de celle attendue : {empreinte}")
    zipfile.ZipFile(archive).extractall(BRUT / "cmapss")


def _lire(chemin: Path) -> pd.DataFrame:
    return pd.read_csv(chemin, sep=r"\s+", header=None, names=COLONNES)


def controler(df: pd.DataFrame) -> None:
    """Arrête tout si les données n'ont pas la forme attendue."""
    if df.isna().any().any():
        raise ValueError("Valeurs manquantes")
    for moteur, vols in df.groupby("moteur")["vol"]:
        if list(vols) != list(range(1, len(vols) + 1)):
            raise ValueError(f"Moteur {moteur} : vols manquants ou désordonnés")


def charger(jeu: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    """Retourne (entraînement, test, vols restants vrais de chaque moteur de test)."""
    dossier = BRUT / "cmapss"
    if not dossier.exists():
        telecharger()
    train, test = _lire(dossier / f"train_{jeu}.txt"), _lire(dossier / f"test_{jeu}.txt")
    rul = pd.read_csv(dossier / f"RUL_{jeu}.txt", header=None).iloc[:, 0]
    rul.index = range(1, len(rul) + 1)
    controler(train)
    controler(test)
    if len(rul) != test["moteur"].nunique():
        raise ValueError("RUL et moteurs de test ne correspondent pas")
    return train, test, rul
