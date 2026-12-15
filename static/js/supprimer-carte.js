"use strict";

let liste_carte_supression = null;  

function activerBoutonsSupprimerCarte() {
    document.querySelectorAll('.btn-supprimer').forEach(bouton => {
        bouton.addEventListener('click', () => supprimerCarte(bouton.dataset.idCarte));
    });
}

async function supprimerCarte(asupprimer) {

    if (asupprimer == null)
        return;

    try{
        const controleur_carte = new AbortController();

        const parametres = {
            "id_carte" : asupprimer,
        }   
        const resultat = await envoyerRequeteAjax(
            "/api/supprimer_carte",
            "POST",
            parametres,
            controleur_carte
        )
        liste_carte_supression.textContent = "";
        if (resultat.cartes.length === 0) {
            const messsage='Aucune carte 🥀';
            const div= afficher_erreur(messsage);
            liste_carte_supression.append(div);   
        }
        else{
            resultat.cartes.forEach(carte => {
            const carte_utilisateur = creerCarteSuppression(carte);
            liste_carte_supression.append(carte_utilisateur);
        });

        }
        activerBoutonsSupprimerCarte();
    }
    catch(err)
    {
         if (err.name === "AbortError") {
            console.log("Une requête Ajax a été annulée");
        } else {
            console.error("Erreur lors d'une requête Ajax");
            console.error(err);
        }
    } 
}
function initialisation_cartes()
    {
        console.log("Fichier supprimer-carte.js initialisé");

        liste_carte_supression = document.getElementById('liste_carte');
        activerBoutonsSupprimerCarte();
    }

    window.addEventListener('load', initialisation_cartes);