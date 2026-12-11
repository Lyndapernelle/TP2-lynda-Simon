
from flask import Blueprint, jsonify, request, abort, render_template, session 

from asyncio import sleep
from flask import Blueprint, jsonify, request,session
from time import sleep
from werkzeug.exceptions import HTTPException

import bd

bp_api = Blueprint("api", __name__)

@bp_api.route('/recherche')
def rechercher():
    peut_faire_offre = False
    nom_pokemon = request.args.get('nom_pokemon',default='').strip()
    if(len(nom_pokemon)<2):
       return jsonify([])
    with bd.creer_connexion() as conn:
        if('courriel' in session and session["courriel"] != 'invite@garneau.ca'):
            peut_faire_offre = True
            pokemons = bd.rechercher_nom(conn=conn, pNom=nom_pokemon,id_collectionneur=session['id'])
        else:
            pokemons = bd.rechercher_nom(conn=conn, pNom=nom_pokemon,id_collectionneur=0)
    return jsonify({"pokemon":pokemons,
                    "peut_faire_offre":peut_faire_offre})

@bp_api.errorhandler(HTTPException)
def gerer_erreur_http(e):
    return (
        jsonify({"code": e.code, "nom": e.name, "description": e.description}),
        e.code,
    )

@bp_api.route('/page_collection')
def rechercheCollection():
    nom_carte = request.args.get('nom_carte', default='').strip()
    if (len(nom_carte)<2):
        return jsonify({"cartes": []})
    with bd.creer_connexion() as conn:
        pokemons = bd.collection_recherche(conn=conn, nom_carte=nom_carte,id_collectionneur=session['id'])       
        return jsonify({
            "cartes": pokemons})     

@bp_api.route('/creer_compte')
def valider_courriel():
    existe = False
    courriel = request.args.get('courriel',default='').strip()
    with bd.creer_connexion() as conn:
        resultat = bd.trouver_courriel(conn=conn,courriel_utilisateur=courriel)
        if resultat is not None:
            existe=True
    return jsonify(existe)

@bp_api.route('/accueil')
def lister_carte_accueil():
    pokemons = ''
    peut_faire_offre = False
    with bd.creer_connexion() as conn:
        if ('courriel' in session and session["courriel"] != 'invite@garneau.ca') :  
            peut_faire_offre = True
            pokemons = bd.affiche_carte_accueil(conn=conn,statut ='',id_collectionneur=session['id'])
            
        else:
            pokemons = bd.accueil_invite(conn=conn)
    return jsonify({"pokemon":pokemons,
                    "peut_faire_offre":peut_faire_offre})

@bp_api.route('/defiler')
def lister_avec_page():
    pokemons = ''
    peut_faire_offre = False
    page = request.args.get("page",type=int,default=1)
    with bd.creer_connexion() as conn:
        if ('courriel' in session and session["courriel"] != 'invite@garneau.ca') :  
            peut_faire_offre = True
            pokemons = bd.affiche_carte_accueil(conn=conn,statut ='',id_collectionneur=session['id'],page=page)
        else:
            pokemons = bd.accueil_invite(conn=conn,page=page)
            
    return jsonify({"pokemon":pokemons,
                    "peut_faire_offre":peut_faire_offre})