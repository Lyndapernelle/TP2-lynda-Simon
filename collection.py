"""
Exercice de page de détails
"""

from flask import Flask, render_template, request, redirect, abort, Blueprint, url_for, session, flash
from flask.logging import create_logger
from flask import current_app
import mysql.connector
from mysql.connector import Error
import uuid
from werkzeug.utils import secure_filename
import bd, os
import re
import html
from config import Config
bp_collection= Blueprint('collection', __name__)
chemin_import = os.path.join(bp_collection.root_path, *["static", "image", "imports"])

@bp_collection.route('/page_collection', methods=["GET"])
def page_de_collection():
    if 'courriel' not in session or session['courriel'] == 'invite@garneau.ca' :
        abort(401,"Vous devez être connecté pour accèder à cette page.")
    with bd.creer_connexion() as conn:
        pokemon = bd.affiche_carte_collection(conn=conn,id_collectionneur = session['id'])
        return render_template("collection/page_collection.jinja", lesPokemons = pokemon, titre = "Collection")

@bp_collection.route('/recherche',methods=["GET"])
def recherche():
    if 'courriel' not in session or session['courriel'] == 'invite@garneau.ca' :
        abort(401,"")
    pNom = request.args.get('nom_pokemon', default='').strip()
    pNumero = request.args.get('numero',type=int)
    pType = request.args.get('types', default='').strip()
    pRarete = request.args.get('rarete',default='').strip()
    pSuperType = request.args.get('supertype')
        
    if not valide_supertype(pType):
        abort(400," Paramètre 'superType' invalide")

    caracteres_interdits = re.compile('<(.*)>.*?|<(.*) />')

    if caracteres_interdits.match(pNom) :
        abort(400," Paramètre 'nom_pokemon' invalide")
    if caracteres_interdits.match(pRarete) :
        abort(400," Paramètre 'rarete' invalide")

    with bd.creer_connexion() as conn:
       resultat = bd.rechercher(conn=conn, pNom=pNom, pNumero=pNumero, pType=pType, pRarete=pRarete, pSuperType=pSuperType)
    return render_template("collection/recherche.jinja", lesPokemons = resultat, titre = "Recherche de pokemon")

@bp_collection.route('/ajout_carte/<string:pokemon_id>', methods=["POST","GET"])
def ajouter(pokemon_id):
    if 'courriel' not in session or session['courriel'] == 'invite@garneau.ca' :
        current_app.logger.warning(f"Accès interdit pour l'ajout d'une carte par {session['courriel']}")
        abort(401,"")
    if request.method == "GET":
        with bd.creer_connexion() as conn:
            resultat = bd.selectionner_carte(conn=conn,id_carte=pokemon_id)
            if resultat is None:
                current_app.logger.error(f"la carte choisie par {session['courriel']} pour l'ajout n'existe pas")
                abort(404, "La carte n'existe pas")
            return render_template('collection/ajout_carte.jinja',titre = "Ajouter une carte", ajouterPokemon = resultat,cout = '',pokemon_id=pokemon_id,
            message_condition = '', message_cout = '', message_statut = '',message_image='') 
    elif request.method == "POST":
        condition_pokemon = request.form.get('condition', default='').strip()
        cout_pokemon = request.form.get('cout', type=int, default=0)
        statut_pokemon = request.form.get('statut', default='').strip()
        fichier = request.files.get('image')
        message_condition = ''
        message_cout = ''
        message_statut = ''
        message_image=''
        valide = True
        src =''
        if not pokemon_id:
            current_app.logger.error(f"Aucune carte sélectionnée par {session['courriel']} pour l'ajout")
            abort(404, "paramêtre 'id_pokemon' invalide")
            
        if not valide_condition(condition_pokemon):
            message_condition = 'Condition invalide'
            current_app.logger.warning(f"Condition invalide lors de l'ajout d'une carte par {session['courriel']}")
            valide = False
        if not (cout_pokemon >= 0):
            message_cout = 'Cout invalide'
            current_app.logger.warning(f"Coût invalide lors de l'ajout d'une carte par {session['courriel']}")
            valide = False
        if not valide_statut(statut_pokemon):
            message_statut = 'statut invalide'
            current_app.logger.warning(f"Statut invalide lors de l'ajout d'une carte par {session['courriel']}")
            valide = False
        if fichier.filename:
            if (len(fichier.filename)<6 or len(fichier.filename)>50):
                message_image="Nom d'image Invalide"
                current_app.logger.warning(f"Nom d'image invalide lors de l'ajout d'une carte par {session['courriel']}")
                valide = False  
            else:
                nom_image = uuid.uuid4().hex[:5] + '_' + secure_filename(fichier.filename)
                chemin_complet = os.path.join(chemin_import, nom_image)
                fichier.save(chemin_complet)
                src = '/static/image/imports/'+ nom_image
        else:
            src='/static/image/image.jpeg'
                   
    if (not valide):
            with bd.creer_connexion() as conn:
                resultat = bd.selectionner_carte(conn=conn,id_carte=pokemon_id)
                if resultat is None:
                    current_app.logger.error(f"la carte choisie par {session['courriel']} pour l'ajout n'existe pas")
                    abort(404, "La carte n'existe pas")
                return render_template('collection/ajout_carte.jinja',titre = "Ajouter  une carte", ajouterPokemon = resultat, cout = cout_pokemon,pokemon_id=pokemon_id,
                message_condition = message_condition, message_cout = message_cout, message_statut = message_statut, message_image=message_image)    

    with bd.creer_connexion() as conn:
        bd.ajouter(conn=conn,id=pokemon_id,id_collectionneur=session['id'],condition_pokemon=condition_pokemon,cout_pokemon=cout_pokemon,statut_pokemon=statut_pokemon,src= src)
        flash('La carte a été ajoutée','succes')
        current_app.logger.info(f"l'ajout d'une carte par {session['courriel']}  a réussie")
        return redirect(url_for('collection.page_de_collection'),
                                    code=303)
    

@bp_collection.route('/modif_carte/<int:coll_id>', methods=["POST","GET"])
def modifier_carte(coll_id):
    if 'courriel' not in session or session['courriel'] == 'invite@garneau.ca' :
        current_app.logger.warning(f"Accès interdit pour la modification d'une carte par {session['courriel']}")
        abort(401,"")
    elif request.method == "GET":
        with bd.creer_connexion() as conn:
            resultat = bd.selectionner(conn=conn,id_coll=coll_id)
            if resultat is None:
                current_app.logger.error(f"la carte choisie par {session['courriel']} pour la modification n'existe pas dans la collection")
                abort(404, "La carte n'existe pas")
            return render_template("collection/modif_carte.jinja", ajouterPokemon = resultat, titre = "Modifier une carte", 
                message_condition = '', message_cout = '', message_statut = '',cout = '', message_image = '')
    elif request.method == "POST": 
        if not coll_id :
            current_app.logger.error(f"Aucune carte sélectionnée par {session['courriel']} pour la modification ")
            abort(404, "paramêtre 'id_pokemon' invalide") 

        fichier = request.files.get('image')
        condition_pokemon = request.form.get('condition', default='').strip()
        cout_pokemon = request.form.get('cout', type=int, default=0)
        statut_pokemon = request.form.get('statut', default='').strip()
        
        message_condition = ''
        message_cout = ''
        message_statut = ''
        message_image=''

        valide = True
        src =''
        
        if not valide_condition(condition_pokemon):
            message_condition = 'Condition invalide'
            current_app.logger.warning(f"Condition invalide lors de la modification d'une carte par {session['courriel']}")
            valide = False
        if not (cout_pokemon >= 0):
            message_cout = 'Cout invalide'
            current_app.logger.warning(f"Coût invalide lors de la modification d'une carte par {session['courriel']}")
            valide = False
        if not valide_statut(statut_pokemon):
            message_statut = 'statut invalide'
            current_app.logger.warning(f"Statut invalide lors de la modification d'une carte par {session['courriel']}")
            valide = False
        if fichier.filename:
            if (len(fichier.filename)<6 or len(fichier.filename)>50):
                message_image="Nom d'image Invalide"
                current_app.logger.warning(f"Nom d'image invalide lors de la modification d'une carte par {session['courriel']}")
                valide = False  
            else:
                nom_image = uuid.uuid4().hex[:5] + '_' + secure_filename(fichier.filename)
                chemin_complet = os.path.join(chemin_import, nom_image)
                fichier.save(chemin_complet)
                src = '/static/image/imports/'+ nom_image
        else:
            src='/static/image/image.jpeg'

        if(not valide):
            with bd.creer_connexion() as conn:
                resultat = bd.selectionner(conn=conn,id_coll=coll_id)
                if resultat is None:
                    current_app.logger.error(f"la carte choisie par {session['courriel']} pour la modification n'existe pas dans la collection")
                    abort(404, "La carte n'existe pas")
                return render_template("collection/modif_carte.jinja", ajouterPokemon = resultat, titre = "Modifier  une carte", 
                    message_condition = message_condition, message_cout = message_cout, message_statut = message_statut,cout = cout_pokemon,
                    message_image = message_image)

        with bd.creer_connexion() as conn:
            bd.modifier(conn = conn,id_coll=coll_id, condition_pokemon = condition_pokemon, cout_pokemon = cout_pokemon,statut_pokemon = statut_pokemon, src = src)
            flash('La carte a été modifiée','succes')
            current_app.logger.info(f"la modification d'une carte par {session['courriel']} a réussie")
            return redirect(url_for('collection.page_de_collection'), code = 303)

@bp_collection.route('/detail/<int:coll_id>', methods = ["GET"])
def afficher_detail(coll_id):
    if not coll_id :
        abort(404,"La carte n'existe pas")     
    else:
        with bd.creer_connexion() as conn:
           resultat = bd.afficher_detail(conn=conn,id=coll_id)
        if not resultat :
            abort(404,"La carte n'existe pas")
        return render_template("collection/detail.jinja", lePokemon = resultat, titre = "Détails")


@bp_collection.route('/liste_offre')
def lister_offre():
    if 'courriel' not in session or session['courriel'] == 'invite@garneau.ca' :
        abort(401,"")
    else:
        with bd.creer_connexion() as conn:
            resultat = bd.lister_offre(conn=conn, id_collectionneur= session['id'])
        return render_template("collection/liste_offre.jinja", titre="Liste Des offres", resultat = resultat) 


@bp_collection.route('/ajout_offre/<int:id_item>', methods= ["POST", "GET"]) 
def ajout_offre(id_item):
    if 'courriel' not in session or session['courriel'] == 'invite@garneau.ca' :
        current_app.logger.warning(f"Accès interdit pour faire une offre par {session['courriel']}")
        abort(401,"")
    if request.method == "GET":  
        if not id_item:
            current_app.logger.error(f"Aucune carte sélectionnée par {session['courriel']} pour l'ajout d'une offre")
            abort(404, "paramêtre 'id_item' invalide")  
        with bd.creer_connexion() as conn:
            resultat = bd.offreCarteAjouter(conn=conn,id=id_item)
            if resultat is None:
                current_app.logger.error(f"la carte choisie par {session['courriel']} pour l'ajout d'une offre n'existe pas dans la collection")
                abort(404, "La carte n'existe pas") 
            return render_template("collection/ajout_offre.jinja", titre="Ajouter une offre", lePokemon = resultat)    
    if request.method == "POST":
        prix_offert = request.form.get("offre", type=int)
        if not (prix_offert >= 0):
            current_app.logger.warning(f"Prix offert invalide lors de l'ajout d'une offre par {session['courriel']}")
            return render_template("collection/ajout_offre.jinja", prix_offert = prix_offert, error = True,lePokemon=carte)
        try:
            with bd.creer_connexion() as conn:
                carte = bd.offreCarteAjouter(conn=conn, id=id_item)
                resultat = bd.obtenir_credit(conn=conn, courriel=session['courriel'])    
                if (prix_offert is None or prix_offert > resultat):
                    current_app.logger.warning(f"Pirx offert invalide lors de l'ajout d'une offre par {session['courriel']}")
                    return render_template("collection/ajout_offre.jinja", prix_offert = prix_offert, error = True,lePokemon=carte)
        except Exception:
            current_app.logger.error(f"Impossible pour {session['courriel']} de faire une offre")
            abort(500,"Le serveur a rencontré une erreur") 
        try :
            with bd.creer_connexion() as conn:
                bd.ajouterOffre(conn=conn, id_item=id_item, id_collectionneur= session['id'], montant= prix_offert)
                flash("L'offre à bien été ajouté",'succes')
                current_app.logger.info(f"l'offre a été ajoutée par {session['courriel']}")
                return redirect(url_for('collection.page_de_collection'), code=303)                           
        except Exception:
                current_app.logger.error(f"Impossible pour {session['courriel']} de faire une offre")
                abort(500,"Le serveur a rencontré une erreur") 

@bp_collection.route('/repondre_offre/<int:offre_id>', methods = ["POST", "GET"])
def repondre_offre(offre_id):
    if 'courriel' not in session or session['courriel'] == 'invite@garneau.ca' :
        current_app.logger.warning(f"Accès interdit pour accepter une offre par {session['courriel']}")
        abort(401,"")  
    if not offre_id:
        current_app.logger.error(f"l'offre choisie par {session['courriel']} pour la modification n'existe pas dans la collection")
        abort(404,"La carte n'existe pas")  
    elif  request.method == "POST":
        reponse = request.form.get('reponse')
        try :
            with bd.creer_connexion() as conn:
                info = bd.obtenirOffres(conn=conn,id=offre_id)
                if reponse == 'acceptée':
                    
                    credit_proprietaire = bd.obtenir_credit(conn=conn,courriel=session['courriel'])
                    credit_collectionneur = bd.obtenir_credit(conn=conn, courriel= info['courriel'])
                    prix_offert = info['prix_offert']
                    credit_proprietaire += prix_offert
                    credit_collectionneur -= prix_offert
                    bd.modifier_credit(conn=conn,credit=credit_proprietaire, courriel=session['courriel'])
                    bd.modifier_credit(conn=conn,credit=credit_collectionneur, courriel=info['courriel'])  
                    bd.modifier_proprietaire(conn= conn, id_item = info['id_elem_collection'],id_nouv_proprio = info['id_collectionneur'])  
                    bd.modifier_statut_offre(conn=conn,id=offre_id,statut='acceptée')
                    flash("L'offre a été acceptée ",'succes')   
                    current_app.logger.info(f"l'offre a été acceptée par {session['courriel']}")
                elif reponse == 'refusée':
                    bd.modifier_statut_offre(conn=conn,id=offre_id,statut='refusée')
                    flash("L'offre a été refusée ",'erreur')
                    current_app.logger.info(f"l'offre a été refusée par {session['courriel']}")
            return redirect(url_for('collection.page_de_collection'), code=303)       
        except Exception:
            current_app.logger.error(f"Impossible pour {session['courriel']} de donner une réponse à l'offre")
            abort(500,"Le serveur a rencontré une erreur") 



                     

def valide_condition(pCondition):
    """ Recoit la condition de la carte en paramêtre et retourne si elle est valide ou non """
    condition_values = ['presque neuve', 'légèrement usée', 'modérément usée', 'très usée', 'abîmée']
    for value in condition_values:
        if (pCondition == value):
            return True
    return False

def valide_statut(pStatut):
    """ Recoit le statut de la carte en paramêtre et retourne si il est valide ou non """
    statut_values = ['disponible', 'recherchée']
    for value in statut_values:
        if (pStatut == value):
            return True
    return False

def valide_supertype(pSupertype):
    """ Recoit le statut de la carte en paramêtre et retourne si il est valide ou non """
    supertype_values = ['','Pokémon', 'Trainer', 'Energy']
    for value in supertype_values:
        if (pSupertype == value):
            return True
    return False

