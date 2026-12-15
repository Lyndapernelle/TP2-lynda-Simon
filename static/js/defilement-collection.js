
"use strict";
let liste_carte_collection2 = null;
let controleur_collection_2 = null;
let page = 1;
let chargement = false;

async function defiler() {

    if (chargement) {
        return;
    }

    if (window.innerHeight + window.scrollY >= 0.95 * document.body.offsetHeight) {

        try {
            chargement = true;

            const page_suivante = page + 1;

            controleur_collection_2 = new AbortController();

            const nom_carte = document.getElementById("nom_carte");

            const parametres = {
                "page": page,
                "nom_carte": nom_carte.value.trim()
            };

            const resultat = await envoyerRequeteAjax(
                "/api/page_collection",
                "GET",
                parametres,
                controleur_collection_2
            );

            page = page_suivante;

            if (resultat.cartes.length === 0) {
                return;
            }

            resultat.cartes.forEach(carte => {
                const element = creerCarte(carte);
                liste_carte_collection2.append(element);
            });

        } catch (err) {
            if (err.name === "AbortError") {
                console.log("Une requête Ajax a été annulée");
            } else {
                console.error("Erreur lors d'une requête Ajax");
                console.error(err);
            }
        } finally {
            chargement = false;
        }
    }
}

function initialisation() {
    liste_carte_collection2 = document.getElementById("liste_carte");
    window.addEventListener("scroll", defiler);
}

window.addEventListener("load", initialisation);
