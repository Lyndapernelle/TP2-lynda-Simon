"use strict"

let prix_offert = null;
let id_carte = null;
let div_erreur = null;
let formulaire_offre = null;
let controleur_offre = null;

async function valider_offre(event) {
    if (event) {
        event.preventDefault();
    }
    const offre = prix_offert.value;
    const carte = id_carte.value;

    if (controleur_offre != null) {
        controleur_offre.abort();
    }

    if (offre.trim() === "" || isNaN(offre) || Number(offre) < 0){
        afficher_message("L'offre doit être supérieure ou égale à 0.", false);
        return;
    }
    try {
        controleur_offre = new AbortController()
        const parametres = {
            "offre" : offre,
            "id_carte": carte
        }
        const resultat = await envoyerRequeteAjax(
            "/api/valider_offre",
            "POST",
            parametres,
            controleur_offre
        )
        if (resultat.verification === false) {
            afficher_message(resultat.message, false);
        }
        else{
            afficher_message("Votre offre a été enregistrée !", true);
        }
    } catch (err) {
        if (err.name === "AbortError") {
            console.log("Une requête Ajax a été annulée")
        } else {
            console.error("Erreur lors d'une requête Ajax");
            console.error(err);
            afficher_message("Une erreur est survenue lors de l'envoi de l'offre.", false);
        }
    }
}

function afficher_message(message, succes){
    div_erreur.textContent = message;
    div_erreur.className = succes
        ? "alert alert-success mt-2"
        : "alert alert-danger mt-2"
}


function initialisation_offre() {
    prix_offert = document.getElementById("prix_offert");
    id_carte = document.getElementById("id_carte");
    div_erreur = document.getElementById("message_erreur");
    formulaire_offre = document.getElementById("form_offre");

    if (formulaire_offre != null)
        formulaire_offre.addEventListener("submit", valider_offre);
}

window.addEventListener("load", initialisation_offre);