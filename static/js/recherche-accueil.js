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
        ajouterElementAuTableau(nom_pokemon.value)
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
            return;
        }
        else{
             resultat.pokemon.forEach(pokemon => {
            const suggestion = document.createElement('li');
            suggestion.textContent = pokemon.name;
            suggestion.addEventListener('click',() => { 
                nom_pokemon.value = pokemon.name; 
                rechercher();
                ajouterElementAuTableau(nom_pokemon.value);
            })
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


 function getTableauDeLocalStorage() {
    const tableau = localStorage.getItem('Pokemons suggérés')
    return tableau ? JSON.parse(tableau) : []
}


function ajouterElementAuTableau(nouvelElement) {

    let tableauEnregistre = getTableauDeLocalStorage()

    const existeDeja = tableauEnregistre.some(el => el === nouvelElement)
    if (!existeDeja) 
        tableauEnregistre.push(nouvelElement)

    localStorage.setItem('Pokemons suggérés', JSON.stringify(tableauEnregistre))
}


function afficherLocalStorage(){
    const pokemon = getTableauDeLocalStorage()

    suggestions.replaceChildren()
    const ul = document.createElement('ul')
    suggestions.append(ul)
    suggestions.classList.add('afficher')
    

    for (const p of pokemon){
        const li = document.createElement('li')
        li.textContent = p
        ul.append(li)
    }

    ul.addEventListener('click', e => {
        nom_pokemon.value = e.target.innerText
        suggestions.replaceChildren()
        suggestions.classList.remove('afficher')
        rechercher();
    })
    
    document.addEventListener('click', gererClickFenetre)

}



function initialisation() {
  liste_pokemon = document.getElementById('liste-pokemon')
  nom_pokemon = document.getElementById('nom_pokemon');
  suggestions = document.getElementById('div-suggestions');
  nom_pokemon.addEventListener("focus",afficherLocalStorage);
  document.getElementById("nom_pokemon").addEventListener("input", afficher_suggestion);
  document.getElementById("form_recherche").addEventListener("submit", rechercher);
}

window.addEventListener("load", initialisation);