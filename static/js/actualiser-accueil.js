"use strict";

let liste_pokemons = null;
let controleur2 = null;

async function actualiser() {
    if (controleur2 != null) {
        controleur2.abort();
    }
    if (nom_pokemon.value.length >2){
        return;
    }
    try {
        const parametres = {
            "page" : page
        }

        controleur2 = new AbortController();
        const resultat = await  envoyerRequeteAjax(
            "/api/accueil",
            "GET",
            parametres, 
            controleur2     
            );
        liste_pokemons.textContent = '';
        if (resultat.pokemon.length===0) {
            const messsage='Aucune carte 🥀'
            const div= afficher_erreur(messsage)
            liste_pokemons.append(div);            
        }
        resultat.pokemon.forEach(pokemon => {
            const carte  = creerCarte(pokemon,resultat.peut_faire_offre);
            liste_pokemons.append(carte);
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
    liste_pokemons = document.getElementById('liste-pokemon');
    setInterval(actualiser,5000);
}

window.addEventListener('load',initialisation)