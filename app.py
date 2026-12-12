from flask import Flask, render_template, session, flash, redirect, request, abort
from flask.logging import create_logger
import mysql.connector
from mysql.connector import Error
import bd
import dotenv
from werkzeug.utils import secure_filename

import re
import os
import html
from config import Config
from collection import bp_collection
from comptes import bp_comptes
from api import bp_api
config = Config()

if not os.getenv('MARIADB_USER'):
    dotenv.load_dotenv('.env')
app = Flask(__name__)
logger = create_logger(app)

app.secret_key = "f78bde7e6d92cfdf4d58392353e16032bb79417924d30ad7b6c733f00131ca71"

app.register_blueprint(bp_collection, url_prefix='/collection')
app.register_blueprint(bp_comptes, url_prefix='/compte')
app.register_blueprint(bp_api, url_prefix="/api")

@app.route('/',)
def index():   
    if 'courriel' not in session or session['courriel'] == 'invite@garneau.ca' :    
        flash('Veuillez vous connecter pour avoir accès à toutes les fonctionnalités.','erreur')
        app.logger.info("Affichage de la page d'accueil en mode invité")
        session['courriel'] = 'invite@garneau.ca'
        session['id'] = 1
        with bd.creer_connexion() as conn:
            pokemon = bd.accueil_invite(conn=conn)
            return render_template("menu/index.jinja", lesPokemons = pokemon, statut='')
    else:
        session.permanent = True
        statut = request.args.get('statut', default='').strip()
        if statut not in ('', 'disponible', 'recherchée'):
            app.logger.warning(f"le statut sélectionné dans l'accueil par {session['courriel']} est invalide ")
            abort(400, "statut invalide")
        with bd.creer_connexion() as conn:
            pokemon = bd.affiche_carte_accueil(conn=conn,statut =statut,id_collectionneur=session['id'])
            app.logger.info(f" filtre par statut {statut} pour {session['courriel']} réussis")
        return render_template("menu/index.jinja", lesPokemons = pokemon, statut= statut)
   

@app.route('/Deconnecter')
def detruire_session():
    courriel  = session['courriel']
    session.clear()
    app.logger.info(f"Déconnexion à {courriel} Réussie ")
    flash('Déconnexion du compte effectué avec succes','succes')
    return redirect('/', code=303)
    
@app.errorhandler(400)
def param_manquant(e):
    logger.exception(e)
    message = "Il manque un paramètres dans la requete "+ e.description
    return render_template("erreur.jinja",message = message),400

@app.errorhandler(401)
def element_inexistant(e):
    logger.exception(e)
    message = "Vous devez vous connecter pour avoir accès à cette page "+e.description
    return render_template("erreur_acces.jinja",message = message),401

@app.errorhandler(403)
def element_inexistant(e):
    logger.exception(e)
    message = "Accès Interdit"+e.description
    return render_template("erreur_acces.jinja",message = message),403

@app.errorhandler(404)
def element_inexistant(e):
    logger.exception(e)
    message = "Élément inexistant "+e.description
    return render_template("erreur.jinja",message = message),404

@app.errorhandler(500)
def erreur_bd(e):
    logger.exception(e)

    message = e.description

    if e.original_exception and isinstance(e.original_exception, mysql.connector.errors.Error):
        message = "Erreur en lien avec la base de donnée."

    return render_template("erreur.jinja", message=message),500

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=config.APP_ENV.lower() == "local")