"use strict";

let liste_pokemon2 = null;
let controleur3 = null;
let page = 1;
async function defiler() {
    if (controleur3 != null) {
        controleur3.abort();
    }
    if (nom_pokemon.value.length >2){
        return;
    }

    if (window.innerHeight + window.scrollY >= 0.95 * document.body.offsetHeight){

        try {
            page++;
            controleur3 = new AbortController();
            const parametres = {
                "page" : page
            }

            const resultat = await  envoyerRequeteAjax(
                "/api/defiler",
                "GET",
                parametres, 
                controleur3     
                );

            if (resultat.pokemon.length===0) {
                return;           
            }
            resultat.pokemon.forEach(pokemon => {
                const carte  = creerCarte(pokemon,resultat.peut_faire_offre);
                liste_pokemon2.append(carte);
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
}

function initialisation(){
    liste_pokemon2 = document.getElementById('liste-pokemon');
    window.addEventListener('scroll',defiler)
}

window.addEventListener('load',initialisation)