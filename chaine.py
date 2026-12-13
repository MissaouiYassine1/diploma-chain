import hashlib

def empreinte(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()

# Chaque bloc : (données, empreinte du bloc précédent)
blocs = []
precedent = "0" * 64  # premier bloc : pas de précédent

for donnee in ["Diplôme de Sara", "Diplôme de Karim", "Diplôme de Lina"]:
    contenu = donnee + precedent
    h = empreinte(contenu)
    blocs.append({"donnee": donnee, "precedent": precedent, "hash": h})
    precedent = h

def verifier_tout(blocs):
    erreurs = []
    precedent = "0" * 64
    for i, b in enumerate(blocs):
        if b["precedent"] != precedent:
            erreurs.append(f"bloc {i} : lien avec le bloc précédent rompu")
        recalcule = empreinte(b["donnee"] + b["precedent"])
        if recalcule != b["hash"]:
            erreurs.append(f"bloc {i} : contenu modifié")
        precedent = recalcule
    return erreurs or ["Chaîne valide"]

print("Avant modification :", verifier_tout(blocs))
blocs[0]["donnee"] = "Diplôme de Sara (mention modifiée)"
print("Après modification :", verifier_tout(blocs))