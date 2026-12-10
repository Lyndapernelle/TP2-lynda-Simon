"use strict";

let nom_pokemon = null;
let controleur = null;
let liste_pokemon = null;
let suggestions = null;
function gererClickFenetre(evenement){
    if (!nom_pokemon.contains(evenement.target)) {
        suggestions.textContent = "";
        suggestions.classList.remove("afficher");
    }
}


async function rechercher(evenement) {
    if (evenement) {
        evenement.preventDefault();
    }
    const achercher = nom_pokemon.value.trim();
    if (controleur != null) {
        controleur.abort();
    }
    suggestions.textContent=''
    if(achercher.length <3){
        liste_pokemon.textContent = ''    
    }
    else{
        controleur = new AbortController()

        const parametres = {
        "nom_pokemon": achercher,
        }
        try {
            const resultat = await envoyerRequeteAjax(
            "/api/recherche",
            "GET",
            parametres, 
            controleur     
            );
            
            liste_pokemon.textContent="";
            if (resultat.pokemon.length===0) {
                const messsage='Aucun résultat  🥀'
                const div= afficher_erreur(messsage)
                liste_pokemon.append(div);            
            }
            else{
                resultat.pokemon.forEach(pokemon => {
                const carte = creerCarte(pokemon,resultat.peut_faire_offre);
                liste_pokemon.append(carte);
            });
            }  
        } 
        catch (err) {
            if (err.name === "AbortError") {
                console.log("Une requête Ajax a été annulée")
            } else {
                console.error("Erreur lors d'une requête Ajax");
                console.error(err);
                liste_pokemon.textContent = "Erreur lors de la requête. Veuillez réessayer."
            }
        }
    }
}

async function afficher_suggestion() {
    const achercher = nom_pokemon.value.trim();
    if (controleur != null) {
        controleur.abort();
    }

    if(achercher.length <3){
        suggestions.textContent = '';
        return;
    }
    controleur = new AbortController()

    const parametres = {
    "nom_pokemon": achercher,
    }
    try {
        const resultat = await envoyerRequeteAjax(
        "/api/recherche",
        "GET",
        parametres, 
        controleur     
        );
        const liste = document.createElement('ul')
        suggestions.textContent = '';
        if (resultat.pokemon.length===0) {
            const messsage='Aucun résultat  🥀';
            const li = document.createElement('li')
            li.textContent = messsage;
            li.addEventListener('click',() => { nom_pokemon.value = ""; rechercher();})
            liste.append(li);
        }
        else{
             resultat.pokemon.forEach(pokemon => {
            const suggestion = document.createElement('li');
            suggestion.textContent = pokemon.name;
            suggestion.addEventListener('click',() => { nom_pokemon.value = pokemon.name; rechercher();})
            liste.append(suggestion);
        });
        }
       
        suggestions.append(liste);
        suggestions.classList.add('afficher');
    } catch (err) {
        if (err.name === "AbortError") {
            console.log("Une requête Ajax a été annulée")
        } else {
            console.error("Erreur lors d'une requête Ajax");
            console.error(err);
            liste_pokemon.textContent = "Erreur lors de la requête. Veuillez réessayer."
        }
    }
    document.addEventListener('click',gererClickFenetre)
}


function initialisation() {
  liste_pokemon = document.getElementById('liste-pokemon')
  nom_pokemon = document.getElementById('nom_pokemon');
  suggestions = document.getElementById('div-suggestions');
  document.getElementById("nom_pokemon").addEventListener("input", afficher_suggestion);
  document.getElementById("form_recherche").addEventListener("submit", rechercher);
}

window.addEventListener("load", initialisation);