"use strict";


let controleur = null;
let liste_utilisateur = null;

function activerBoutonsSupprimer() {
    document.querySelectorAll('.btn-supprimer').forEach(bouton => {
        bouton.addEventListener('click', () => supprimerCompte(bouton.dataset.courriel));
    });
}

async function supprimerCompte(asupprimer) {
    if (controleur != null) {
        controleur.abort();
    }

    if ((asupprimer === 'admin@cegepgarneau.ca')  || (asupprimer === 'invite@cegepgarneau.ca')) {
        return;
    }
    try {
        controleur = new AbortController();
        
        const parametres = {
            "courriel" : asupprimer,
        }

        const resultat = await envoyerRequeteAjax(
            "/api/collectionneur",
            "POST",
            parametres,
            controleur
        )
        liste_utilisateur.textContent = "";
        if (resultat.utilisateurs.length === 0) {
            const messsage='Aucun Collectionneur 🥀'
            const div= afficher_erreur(messsage)
            liste_utilisateur.append(div);   
        }
        else{
            resultat.utilisateurs.forEach(utilisateur => {
            const carte_utilisateur = creerUtilisateur(utilisateur,resultat.estAdmin);
            liste_utilisateur.append(carte_utilisateur);
        });

        }
        activerBoutonsSupprimer();
    } catch (err) {
        if (err.name === "AbortError") {
                console.log("Une requête Ajax a été annulée")
        } else {
            console.error("Erreur lors d'une requête Ajax");
            console.error(err);
        }
    }
}

function initialisation()
{
    liste_utilisateur = document.getElementById('liste_utilisateur');
    activerBoutonsSupprimer();
}

window.addEventListener('load', initialisation);