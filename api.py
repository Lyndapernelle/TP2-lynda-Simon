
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
    if not nom_pokemon :
        abort(400,'Paramètre nom_pokemon manquant')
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

@bp_api.route('/creer_compte')
def valider_courriel():
    if not'courriel' in  session or session["courriel"] == 'invite@garneau.ca' :
        abort(401,'Vous devez être connecté pour effectué cette opération')
    elif session["courriel"] != 'admin@garneau.ca':
        abort(403,'Vous ne pouvez pas effectruer cette opération')
    existe = False
    courriel = request.args.get('courriel',default='').strip()
    if not courriel:
        abort(400,'Paramètre courriel manquant')
    with bd.creer_connexion() as conn:
        resultat = bd.trouver_courriel(conn=conn,courriel_utilisateur=courriel)
        if resultat is not None:
            existe=True
    return jsonify(existe)

@bp_api.route('/accueil')
def lister_carte_accueil():
    pokemons = ''
    peut_faire_offre = False
    page = request.args.get("page",type=int,default=1)
    with bd.creer_connexion() as conn:
        if ('courriel' in session and session["courriel"] != 'invite@garneau.ca') :  
            peut_faire_offre = True
            pokemons = bd.affiche_carte_accueil_actualiser(conn=conn,statut ='',id_collectionneur=session['id'],page=page)
            
        else:
            pokemons = bd.accueil_invite_actualiser(conn=conn,page=page)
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

@bp_api.route('/collectionneur',methods=['POST'])
def supprimer_compte():
    utilisateurs = []
    estAdmin = False
    if not'courriel' in  session or session["courriel"] == 'invite@garneau.ca' :
        abort(401,'Vous devez être connecté pour effectué cette opération')
    elif session["courriel"] != 'admin@garneau.ca':
        abort(403,'Vous ne pouvez pas effectruer cette opération')
    estAdmin = True
    courriel = request.form.get('courriel',default='').strip()
    if not courriel:
        abort(400,'Paramètre courriel manquant')
    with bd.creer_connexion() as conn:
        bd.desactiver_compte(conn=conn,courriel=courriel)
        utilisateurs =  bd.lister_utilisateur(conn=conn)
    return jsonify({'utilisateurs': utilisateurs,
                    'estAdmin' : estAdmin})

@bp_api.route('/page_collection')
def recherche_collection():
    if not'courriel' in  session or session["courriel"] == 'invite@garneau.ca' : 
        abort(401,'Vous devez être connecté pour effectué cette opération')

    nom_carte = request.args.get('nom_carte', default='').strip()
    page = request.args.get('page', default=1, type=int)

    if page < 1:
        abort(400, 'Numéro de page invalide')
    limite = 10
    debut = (page - 1) * limite    
    if len(nom_carte) < 2:
        return jsonify({
            "cartes": [],
            "peut_changer": False
        })    
    with bd.creer_connexion() as conn:
        pokemons = bd.collection_recherche(conn=conn, nom_carte=nom_carte,id_collectionneur=session['id'])    
        cartes = pokemons[debut:debut + limite]   
        return jsonify({
            "cartes": cartes,
            "peut_charger": len(pokemons) > debut + limite})  

@bp_api.route('/supprimer_carte', methods=["POST"]) 
def supprimer_carte():
    if not 'courriel' in session or session["courriel"] == 'invite@garneau.ca' : 
        abort(401,'Vous devez être connecté pour effectué cette opération')
    id_carte = request.form.get('id_carte', default='').strip()
    if not id_carte:
        abort(400,'Paramètre id_carte manquant')
    with bd.creer_connexion() as conn: 
        bd.desactiver_carte(conn=conn, id_carte=id_carte, id_collectionneur= session['id'])
        cartes = bd.lister_carte_collection(conn=conn, id_collectionneur = session['id'])
        return jsonify({
            'cartes': cartes
        })

@bp_api.route('/valider_offre', methods=["POST"])
def validation_offre():
    offre = request.form.get('offre', type=int)
    id_carte = request.form.get('id_carte', type=int)
    if not'courriel' in  session or session["courriel"] == 'invite@garneau.ca' :
        abort(401,'Vous devez être connecté pour effectué cette opération')    
    if id_carte is None:
        return jsonify({
            'verification': False,
            'message': "La carte doit exister dans la collection"
        })
    if offre is None:
       return jsonify({
           'verification': False,
           'message': "Le montant de de l'offre est invalide"
       })
    if offre < 0:
        return jsonify({
            'verification': False,
            'message': "L'offre doît être supérieur à 0"
        })
    try:

        with bd.creer_connexion() as conn:
            credits = bd.obtenir_credit(conn=conn, courriel=session['courriel'])
        if credits < offre :
            return jsonify({
                'verification' : False,
                'message' : "L'utilisateur doit avoir assez de fond"
            })
    except Exception:
        abort(500,"Le serveur a rencontré une erreur") 
    else:
        with bd.creer_connexion() as conn:
            bd.ajouterOffre(conn=conn, id_item=id_carte, id_collectionneur= session['id'], montant= offre)
        return jsonify({
            'verification' : True,
            'message' : ""
        })



@bp_api.app_errorhandler(400)
@bp_api.app_errorhandler(401)
@bp_api.app_errorhandler(403)
@bp_api.app_errorhandler(404)
def gerer_erreur(e):
    return (jsonify({"code": e.code, "nom": e.name, "description": e.description}),e.code,)