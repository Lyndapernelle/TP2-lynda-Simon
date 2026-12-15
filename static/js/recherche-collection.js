"use strict"

let nom_carte = null;
let contenuInitialCollection = null;
let controleur_collection_1 = null;
let liste_carte_collection1 = null;

function gererClickFenetreCollection(evenement){
    const clickDansInput = nom_carte.contains(evenement.target);

    console.log("Clic dans la zone cliquable ? " + clickDansInput);

    if (!clickDansInput) 
        document.removeEventListener("click",gererClickFenetreCollection)    
}

function afficher_erreurCollection(messsage){
    const div = document.createElement('div')
    div.classList.add('text-center');
    
    const p = document.createElement("p");
    p.textContent= messsage;
    p.classList.add('fs-2', 'fw-bold', 'mt-3');

    div.append(p);
    return div;
}

function creerLigne(texte) {
    const li = document.createElement("li");
    li.className = "list-group-item";
    li.textContent = texte;
    return li;
}

function creerBouton(texte, url) {
    const lien = document.createElement("a");
    lien.href = url;
    lien.className = "btn btn-primary btn-sm mt-1 mb-1 rounded-pill";
    lien.textContent = texte;
    return lien;
}

function creerCarte(p) {
    const carte = document.createElement("div");
    carte.className = "card";
    carte.style.width = "17rem";

    const img = document.createElement("img");
    img.src = p.photo;
    img.className = "card-img-top";
    img.alt = "Image Pokemon";
    carte.append(img);

    const corps = document.createElement("div");
    corps.className = "card-body";
    const titre = document.createElement("h5");
    titre.className = "card-title";
    titre.textContent = p.name;
    corps.append(titre);
    carte.append(corps);

    const liste = document.createElement("ul");
    liste.className = "list-group list-group-flush";

    if (p.types != null) {
        const types = p.types.replace(/[\[\]']/g, "");
        liste.append(creerLigne("Type : " + types));
    }
    if (p.set_num != null) liste.append(creerLigne("Valeur : " + p.set_num));
    if (p.rarity != null) liste.append(creerLigne("Rareté : " + p.rarity));
    if (p.condition != null) liste.append(creerLigne("Condition : " + p.condition));
    if (p.cost != null) liste.append(creerLigne("Coût : " + p.cost));
    if (p.status != null) liste.append(creerLigne("Status : " + p.status));
    carte.append(liste);

    const boutons = document.createElement("div");
    boutons.className = "d-flex justify-content-center align-items-center gap-3";
    boutons.append(creerBouton("Afficher les détails", `/collection/detail/${p.id}`));
    carte.append(boutons); 

    return carte;
}

async function rechercher_collection(){
    const aChercher = nom_carte.value.trim();

    if (controleur_collection_1 != null) 
        controleur_collection_1.abort();     
    if (aChercher.length <3){
        controleur_collection_1 = null;
        liste_carte_collection1.innerHTML = contenuInitialCollection;
        return;
    }

    
    const nouvControleur_collection = new AbortController();
    controleur_collection_1 = nouvControleur_collection;
    
    const parametres = {
        "nom_carte": aChercher
    }
    
    try{
        const resultats = await envoyerRequeteAjax(
            "/api/page_collection",
            "GET",
            parametres,
            nouvControleur_collection     
        );

        if (len(nom_carte)<2)
            return [];
        
        liste_carte_collection1.innerHTML = "";

        if (resultats.cartes.length === 0){
            const message='Aucun résultat  🥀';
            const div = afficher_erreurCollection(message); 
            liste_carte_collection1.append(div);
        }
        else{
            resultats.cartes.forEach(pokemon => {
                const carte = creerCarte(pokemon);
                liste_carte_collection1.append(carte);
            });
        }
    }
    catch (err)
    {
         if (err.name === "AbortError") {
            console.log("Une requête Ajax a été annulée")
        } else {
            console.error("Erreur lors d'une requête Ajax");
            console.error(err);
            liste_carte_collection1.textContent = "Erreur lors de la requête. Veuillez réessayer."
        }
    } 
    finally{
        if (controleur_collection_1 === nouvControleur_collection)
            controleur_collection_1 = null;
    }
}

function initialisation_collection() {
  liste_carte_collection1 = document.getElementById('liste_carte')
  contenuInitialCollection = liste_carte_collection1.innerHTML;
  nom_carte = document.getElementById('nom_carte');

  document.getElementById("nom_carte").addEventListener("input", rechercher_collection);
  document.getElementById("form_recherche_collection").addEventListener("submit", rechercher_collection);
}

window.addEventListener("load", initialisation_collection);


