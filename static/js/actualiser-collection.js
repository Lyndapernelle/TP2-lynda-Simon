"use strict";

let liste_carte_collection3 = null;
let controleur_collection_3 = null;

async function actualiser() {
    if (controleur_collection_3 != null) {
        controleur_collection_3.abort();
    }
    if (nom_carte.value.length >2){
        return;
    }
    page = 1;
    try {
        const parametres = {
            "page" : page,
            "nom_carte" : nom_carte.value
        }

        controleur_collection_3 = new AbortController();
        const resultat = await  envoyerRequeteAjax(
            "/api/page_collection",
            "GET",
            parametres, 
            controleur_collection_3     
            );
        liste_carte_collection3.textContent = '';
        if (resultat.cartes.length===0) {
            const messsage='Aucune carte 🥀'
            const div= afficher_erreur(messsage)
            liste_carte_collection3.append(div);            
        }
        resultat.cartes.forEach(carte => {
            const carte  = creerCarteSuppression(carte);
            liste_carte_collection3.append(carte);
        });
        
    } catch (err) {
        if (err.name === "AbortError") {
                console.log("Une requête Ajax a été annulée")
        } else {
            console.error("Erreur lors d'une requête Ajax");
            console.error(err);
        }
    }
}

function initialisation(){
    liste_carte_collection3 = document.getElementById('liste_carte');
    setInterval(actualiser,5000);
}

window.addEventListener('load',initialisation)