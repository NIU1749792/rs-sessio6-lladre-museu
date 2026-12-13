"""Lectura, validació, desament i ordenació del rànquing del joc."""

import json
import os

MAX_NOM = 12
MAX_PUNTUACIONS = 5

MISSATGE_NOM_NO_VALID = "Nom no vàlid"
MISSATGE_NO_ES_POT_DESAR = "No es pot desar la puntuació"


def normalitzar_nom(nom):
    """Retorna el nom sense espais als extrems o None si no és vàlid."""
    if not isinstance(nom, str):
        return None
    nom = nom.strip()
    if len(nom) < 1 or len(nom) > MAX_NOM:
        return None
    return nom


def validar_nom(nom):
    """Retorna True si el nom té entre 1 i 12 caràcters útils."""
    return normalitzar_nom(nom) is not None


def _entrada_valida(entrada):
    if not isinstance(entrada, dict):
        return False
    if not isinstance(entrada.get("nom"), str):
        return False
    temps = entrada.get("temps")
    return isinstance(temps, (int, float)) and not isinstance(temps, bool)


def llegir_ranquing(fitxer):
    """Retorna les puntuacions del fitxer o una llista buida si no existeix."""
    try:
        with open(fitxer, "r", encoding="utf-8") as maneig:
            dades = json.load(maneig)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []
    if not isinstance(dades, list):
        return []
    return [
        {"nom": entrada["nom"], "temps": int(entrada["temps"])}
        for entrada in dades
        if _entrada_valida(entrada)
    ]


def desar_ranquing(fitxer, puntuacions):
    """Desa la llista de puntuacions al fitxer JSON."""
    directori = os.path.dirname(fitxer)
    if directori:
        os.makedirs(directori, exist_ok=True)
    with open(fitxer, "w", encoding="utf-8") as maneig:
        json.dump(puntuacions, maneig, ensure_ascii=False, indent=2)


def ordenar_ranquing(puntuacions):
    """Retorna el top 5 ordenat per temps, mantenint l'ordre en els empats."""
    return sorted(puntuacions, key=lambda entrada: entrada["temps"])[
        :MAX_PUNTUACIONS
    ]


def obtenir_ranquing(fitxer):
    """Retorna el top 5 actual del fitxer del rànquing."""
    return ordenar_ranquing(llegir_ranquing(fitxer))


def afegir_puntuacio(fitxer, nom, temps):
    """Afegeix una puntuació al rànquing i retorna el top 5 actualitzat."""
    nom_normalitzat = normalitzar_nom(nom)
    if nom_normalitzat is None:
        raise ValueError(MISSATGE_NOM_NO_VALID)
    puntuacions = llegir_ranquing(fitxer)
    puntuacions.append({"nom": nom_normalitzat, "temps": int(temps)})
    top = ordenar_ranquing(puntuacions)
    desar_ranquing(fitxer, top)
    return top
