"""
Script de téléchargement et fusion des PDFs - dossier communique
Site : https://decsup.bj

Usage :
    pip install pypdf requests pdfplumber pytesseract pdf2image
    + Installer Tesseract OCR : https://github.com/UB-Mannheim/tesseract/wiki
    python fusion_communique.py

Le fichier final sera : communique_fusionne.pdf
"""

import requests
import io
from pypdf import PdfWriter, PdfReader
import pdfplumber

BASE_URL = "https://decsup.bj/uploads/communique/document_{}.pdf"
OUTPUT_FILE = "communique_fusionne.pdf"
MAX_DOC = 300
MAX_MANQUANTS = 5

# Chemin Tesseract sur Windows (adapter si nécessaire)
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def telecharger_pdf(url):
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200 and r.headers.get("Content-Type", "").startswith("application/pdf"):
            return r.content
        return None
    except Exception:
        return None

def nettoyer_texte(texte):
    """Corrige les problèmes d'encodage courants."""
    remplacements = {
        "Ø": "é", "ó": "é", "è": "è", "à": "à", "ê": "ê",
        "â": "â", "î": "î", "ô": "ô", "û": "û", "ù": "ù",
        "ç": "ç", "ë": "ë", "ï": "ï", "ü": "ü",
    }
    for ancien, nouveau in remplacements.items():
        texte = texte.replace(ancien, nouveau)
    return texte

def extraire_titre_texte(contenu_bytes):
    """Tente d'extraire le titre via le texte numérique (pdfplumber)."""
    try:
        with pdfplumber.open(io.BytesIO(contenu_bytes)) as pdf:
            if not pdf.pages:
                return None
            mots = pdf.pages[0].extract_words(extra_attrs=["size"])
            if not mots:
                return None
            taille_max = max(m["size"] for m in mots)
            seuil = taille_max * 0.85
            mots_titre = [m for m in mots if m["size"] >= seuil]
            if not mots_titre:
                return None
            mots_titre.sort(key=lambda m: (round(m["top"]), m["x0"]))
            premiere_ligne_top = round(mots_titre[0]["top"])
            titre_ligne = [m["text"] for m in mots_titre if abs(round(m["top"]) - premiere_ligne_top) < 5]
            titre = " ".join(titre_ligne).strip()
            return nettoyer_texte(titre) if titre else None
    except Exception:
        return None

def extraire_titre_ocr(contenu_bytes):
    """Utilise l'OCR pour extraire le titre d'un PDF scanné."""
    try:
        from pdf2image import convert_from_bytes
        images = convert_from_bytes(contenu_bytes, first_page=1, last_page=1, dpi=200)
        if not images:
            return "(titre non trouvé)"
        # OCR sur la partie haute de la page (30% supérieur = zone du titre)
        img = images[0]
        hauteur = img.height
        zone_titre = img.crop((0, 0, img.width, int(hauteur * 0.30)))
        texte = pytesseract.image_to_string(zone_titre, lang="fra")
        # Prendre la première ligne non vide
        lignes = [l.strip() for l in texte.splitlines() if l.strip()]
        return lignes[0] if lignes else "(titre non trouvé)"
    except Exception as e:
        return f"(OCR erreur: {e})"

def extraire_titre(contenu_bytes):
    """Essaie d'abord le texte numérique, puis OCR si nécessaire."""
    titre = extraire_titre_texte(contenu_bytes)
    if titre:
        return titre
    # Fallback OCR pour PDFs scannés
    return extraire_titre_ocr(contenu_bytes)

def main():
    print("=" * 70)
    print("  Fusion PDF - dossier communique / decsup.bj")
    print("=" * 70)

    writer = PdfWriter()
    total_pages = 0
    fichiers_fusionnes = []
    manquants_consecutifs = 0

    for i in range(1, MAX_DOC + 1):
        url = BASE_URL.format(i)
        print(f"  Téléchargement : document_{i}.pdf ...", end=" ", flush=True)

        contenu = telecharger_pdf(url)

        if contenu:
            try:
                reader = PdfReader(io.BytesIO(contenu))
                nb_pages = len(reader.pages)
                for page in reader.pages:
                    writer.add_page(page)
                total_pages += nb_pages
                fichiers_fusionnes.append(i)
                manquants_consecutifs = 0

                titre = extraire_titre(contenu)
                print(f"✅ ({nb_pages} page(s)) | 📌 {titre}")
            except Exception as e:
                print(f"⚠️  Erreur lecture PDF : {e}")
                manquants_consecutifs += 1
        else:
            print("❌ Non trouvé")
            manquants_consecutifs += 1

        if manquants_consecutifs >= MAX_MANQUANTS:
            print(f"\n  → {MAX_MANQUANTS} fichiers manquants consécutifs, arrêt.")
            break

    if fichiers_fusionnes:
        with open(OUTPUT_FILE, "wb") as f:
            writer.write(f)

        print("\n" + "=" * 70)
        print(f"  ✅ Fusion terminée !")
        print(f"  📄 Fichiers fusionnés : {len(fichiers_fusionnes)}")
        print(f"     (document_{fichiers_fusionnes[0]}.pdf → document_{fichiers_fusionnes[-1]}.pdf)")
        print(f"  📑 Nombre total de pages : {total_pages}")
        print(f"  💾 Fichier de sortie : {OUTPUT_FILE}")
        print("=" * 70)
    else:
        print("\n  ❌ Aucun fichier PDF trouvé. Vérifiez l'URL de base.")

if __name__ == "__main__":
    main()