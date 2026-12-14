"use strict";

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

function creerCarte(p,peut_faire_offre) {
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

    if(peut_faire_offre ===true){
        boutons.append(creerBouton("Faire une offre ", `/collection/ajout_offre/${p.id}`));
    }
    carte.append(boutons);  

    return carte;
}

function afficher_erreur(messsage){
    const div = document.createElement('div')
    div.classList.add('text-center')

    const image = document.createElement("img");
    image.src = '../static/image/iconeVide.png'
    image.alt = 'Aucun résultat'
    image.classList.add('w-75')
    
    const p = document.createElement("p");
    p.textContent= messsage
    p.classList.add('fs-2', 'fw-bold', 'mt-3')

    div.append(image);
    div.append(p);
    return div;

}

function creerUtilisateur(utilisateur,estAdmin) {
    const carte = document.createElement("div");
    carte.className = "card";
    carte.style.width = "15rem";

    const img = document.createElement("img");
    img.src = "../static/image/image_utilisateur.png";
    img.className = "card-img-top";
    img.alt = "Image utilisteur";
    carte.append(img);

    const corps = document.createElement("div");
    corps.className = "card-body";
    const titre = document.createElement("h5");
    titre.className = "card-title";
    titre.textContent = utilisateur.courriel;
    corps.append(titre);
    carte.append(corps);

    const actions = document.createElement("div");
    actions.className = "d-flex justify-content-center gap-3 mb-3";

    const bouton = creerBouton("Détails", `/compte/liste_utilisateur/${utilisateur.courriel}`);
    bouton.className = "btn btn-primary";
    actions.append(bouton);

    if (estAdmin && utilisateur.courriel !== "admin@garneau.ca") {
        const supprimer = document.createElement("button");
        supprimer.type = "button";
        supprimer.textContent = "Supprimer";
        supprimer.className = "btn btn-primary btn-supprimer";
        supprimer.dataset.courriel = utilisateur.courriel;
        actions.append(supprimer);
    }
    carte.append(actions);
    return carte;
}

function creerCarteSuppression(p) {
    const carte = document.createElement("div");
    carte.className = "card";
    carte.style.width = "15rem";

    const img = document.createElement("img");
    img.src = p.photo;
    img.className = "card-img-top p-2";
    img.alt = "Image Pokemon";
    carte.append(img);

    const corps = document.createElement("div");
    corps.className = "card-body p-4";

    const titre = document.createElement("h5");
    titre.className = "card-title";
    titre.textContent = p.name;

    corps.append(titre);
    carte.append(corps);

    const liste = document.createElement("ul");
    liste.className = "list-group list-group-flush";

    function ajouterInformation(texte) {
        const li = document.createElement("li");
        li.className = "list-group-item";
        li.textContent = texte;
        liste.append(li);
    }

    if (p.types != null)
        ajouterInformation("Type : " + p.types.replace(/[\[\]']/g, ""));

    if (p.set_num != null)
        ajouterInformation("Valeur : " + p.set_num);

    if (p.rarity != null)
        ajouterInformation("Rareté : " + p.rarity);

    if (p.condition != null)
        ajouterInformation("Condition : " + p.condition);

    if (p.cost != null)
        ajouterInformation("Coût : " + p.cost);

    if (p.status != null)
        ajouterInformation("Status : " + p.status);

    const ligneBoutons = document.createElement("li");
    ligneBoutons.className = "list-group-item text-center";

    const boutons = document.createElement("div");
    boutons.className = "d-flex gap-2";

    const details = document.createElement("a");
    details.href = `/collection/detail/${p.id}`;
    details.className = "btn btn-primary mt-1 mb-1";
    details.textContent = "Afficher les détails";

    const supprimer = document.createElement("button");
    supprimer.type = "button";
    supprimer.className = "btn btn-primary mt-1 mb-1 btn-supprimer";
    supprimer.dataset.idCarte = p.id;
    supprimer.textContent = "Supprimer la carte";

    boutons.append(details);
    boutons.append(supprimer);

    ligneBoutons.append(boutons);
    liste.append(ligneBoutons);

    carte.append(liste);

    return carte;
}