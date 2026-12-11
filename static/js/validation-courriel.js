"use strict"

let courriel = null;
let div_erreur = null;
let controleur = null;
let formulaire_creer = null;

async function valider_Courriel(even) {
    if (even) {
        even.preventDefault();
    }
    const averifier = courriel.value;
    if (controleur != null) {
        controleur.abort();
    }
    try {
        controleur = new AbortController()
        const parametres = {
            "courriel" : averifier,
        }
        const resultat = await envoyerRequeteAjax(
            "/api/creer_compte",
            "GET",
            parametres,
            controleur
        )
        if (resultat === true) {
            div_erreur.textContent = 'Courriel déjà  utilisé par un autre utilisateur'
        }
        else{
            div_erreur.textContent = ''
        }
    } catch (err) {
        if (err.name === "AbortError") {
            console.log("Une requête Ajax a été annulée")
        } else {
            console.error("Erreur lors d'une requête Ajax");
            console.error(err);
        }
    }
}


function initialisation_collection() {
    courriel = document.getElementById('courriel')
    div_erreur = document.getElementById('message_courriel');
    formulaire_creer  = document.getElementById('form-creer')

    courriel.addEventListener('blur', valider_Courriel);
    courriel.addEventListener('input', ()=> {
    if (div_erreur.textContent !=='') {
        valider_Courriel();
    }});

    formulaire_creer.addEventListener('submit', (even) => {
        valider_Courriel()
        if (div_erreur.textContent !=='') {
            even.preventDefault();
        }
    })
}

window.addEventListener("load", initialisation_collection);