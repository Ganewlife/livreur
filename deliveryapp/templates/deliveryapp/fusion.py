"""
Script de téléchargement et fusion des PDFs - dossier communique
Site : https://decsup.bj

Usage :
    pip install pypdf requests
    python fusion_communique.py
"""

import requests
from pypdf import PdfWriter, PdfReader
import io

BASE_URL = "https://decsup.bj/uploads/communique/document_{}.pdf"
OUTPUT_FILE = "communique_fusionne.pdf"
MAX_DOC = 500  # Numéro max à tester

def telecharger_pdf(url):
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200:
            return r.content
        return None
    except Exception:
        return None

def main():
    print("=" * 55)
    print("  Fusion PDF - dossier communique / decsup.bj")
    print("=" * 55)

    writer = PdfWriter()
    total_pages = 0
    fichiers_fusionnes = []

    for i in range(200, MAX_DOC + 1):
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
                print(f"✅ ({nb_pages} page(s))")
            except Exception as e:
                print(f"⚠️  Erreur lecture PDF : {e}")
        else:
            print("❌ Non trouvé")

    # Sauvegarde
    if fichiers_fusionnes:
        with open(OUTPUT_FILE, "wb") as f:
            writer.write(f)

        print("\n" + "=" * 55)
        print(f"  ✅ Fusion terminée !")
        print(f"  📄 Fichiers fusionnés : {len(fichiers_fusionnes)}")
        print(f"  📑 Nombre total de pages : {total_pages}")
        print(f"  💾 Fichier de sortie : {OUTPUT_FILE}")
        print("=" * 55)
    else:
        print("\n  ❌ Aucun fichier PDF trouvé.")

if __name__ == "__main__":
    main()