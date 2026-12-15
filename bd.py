"""
Connexion à la BD
"""

import types
import os
import contextlib
import mysql.connector
from config import Config
from flask import abort, jsonify
from flask import flash
config = Config


@contextlib.contextmanager
def creer_connexion():
    """Pour créer une connexion à la BD"""
    conn = mysql.connector.connect(
        user=os.getenv('MARIADB_USER'),
        password=os.getenv('MARIADB_PASSWORD'),
        host=os.getenv('DB_HOST'),
        database=os.getenv('MARIADB_DATABASE'),
        raise_on_warnings=True,
    )

    # Pour ajouter la méthode getCurseur() à l'objet connexion
    conn.get_curseur = types.MethodType(get_curseur, conn)

    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    else:
        conn.commit()
    finally:
        conn.close()


@contextlib.contextmanager
def get_curseur(self):
    """Permet d'avoir les enregistrements sous forme de dictionnaires"""
    curseur = self.cursor(dictionary=True)
    try:
        yield curseur
    finally:
        curseur.close()

def accueil_invite(conn,page=1):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute(
                "select ci.id, ci.card_id, ci.`condition`, ci.cost, ci.status, ci.photo, " +
                "pc.name, pc.set_num, pc.types, pc.rarity " +
                "FROM collection_items ci " +
                "JOIN pokemon_card pc ON pc.id = ci.card_id " +
                "WHERE ci.status like 'disponible' " +
                "ORDER BY ci.added_date DESC " +
                "limit %(limite)s OFFSET %(offset)s",
                {
                    "limite": get_limite(page=page),
                    "offset" : get_offset(page=page)
                }
            )
        except Exception:
            abort(500,"Le serveur a rencontré une erreur.")
        pokemon = curseur.fetchall()
        return pokemon

def accueil_invite_actualiser(conn,page):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute(
                "select ci.id, ci.card_id, ci.`condition`, ci.cost, ci.status, ci.photo, " +
                "pc.name, pc.set_num, pc.types, pc.rarity " +
                "FROM collection_items ci " +
                "JOIN pokemon_card pc ON pc.id = ci.card_id " +
                "WHERE ci.status like 'disponible' " +
                "ORDER BY ci.added_date DESC " +
                "limit %(limite)s",
                {
                    "limite": (3 + 3 *page)
                }
            )
        except Exception:
            abort(500,"Le serveur a rencontré une erreur.")
        pokemon = curseur.fetchall()
        return pokemon

def affiche_carte_accueil(conn,statut,id_collectionneur, page=1):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute(
            "SELECT ci.id,ci.id_collectionneur, ci.card_id, ci.`condition`, ci.cost, ci.status, ci.photo, pc.name, pc.set_num, pc.types, pc.rarity "
            "FROM collection_items ci "
            "JOIN pokemon_card pc ON pc.id = ci.card_id "
            "WHERE (%(statut)s = '' OR ci.status = %(statut)s) " 
            "AND (ci.id_collectionneur != %(id_collectionneur)s) "
            "ORDER BY ci.added_date DESC "
            "limit %(limite)s OFFSET %(offset)s",
            {
                'statut': statut,
                'id_collectionneur':id_collectionneur,
                "limite": get_limite(page=page),
                "offset" : get_offset(page=page)
            }
            )
        except Exception:
                abort(500,"Le serveur a rencontré une erreur.")
        pokemon = curseur.fetchall()
        return pokemon

def affiche_carte_accueil_actualiser(conn,statut,id_collectionneur, page):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute(
            "SELECT ci.id,ci.id_collectionneur, ci.card_id, ci.`condition`, ci.cost, ci.status, ci.photo, pc.name, pc.set_num, pc.types, pc.rarity "
            "FROM collection_items ci "
            "JOIN pokemon_card pc ON pc.id = ci.card_id "
            "WHERE (%(statut)s = '' OR ci.status = %(statut)s) " 
            "AND (ci.id_collectionneur != %(id_collectionneur)s) "
            "ORDER BY ci.added_date DESC "
            "limit %(limite)s",
            {
                'statut': statut,
                'id_collectionneur':id_collectionneur,
                "limite": (3 + 3 *page)
            }
            )
        except Exception:
                abort(500,"Le serveur a rencontré une erreur.")
        pokemon = curseur.fetchall()
        return pokemon

def get_offset(page):
    if page == 1:
        return 0
    else:
        return 3 + 3 *page

def get_limite(page):
    if page == 1:
        return 6
    else:
        return 3

def affiche_carte_collection(conn,id_collectionneur):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute(
            "SELECT ci.id, ci.card_id, ci.`condition`, ci.cost, ci.status, ci.photo, pc.name, pc.set_num, pc.types, pc.rarity "
            "FROM collection_items ci "
            "JOIN pokemon_card pc ON pc.id = ci.card_id "
            "WHERE ci.id_collectionneur = %(id_collectionneur)s " 
            "AND ci.status != 'inactif' "
            "ORDER BY ci.added_date DESC",
            {
                'id_collectionneur': id_collectionneur
            }
            )
        except Exception:
                abort(500,"Le serveur a rencontré une erreur.")
        pokemon = curseur.fetchall()
        return pokemon


def rechercher(conn, pNom, pNumero, pType, pRarete, pSuperType):
      with conn.get_curseur() as curseur:
                try:
                    curseur.execute("select id, name, set_num, types, supertype ,rarity from pokemon_card "+
                        "where name like %(nom_pokemon)s and "+
                        "(set_num = %(numero)s or %(numero)s is null) and "+
                        "(types = %(type_pokemon)s or %(type_pokemon)s = '') and "+
                        "rarity like %(rarete_pokemon)s and "+
                        "supertype = %(supertype_pokemon)s order by name "+
                        "LIMIT 50",
                    {
                        'nom_pokemon':'%'+pNom+'%',
                        'numero' : pNumero,
                        'type_pokemon' : pType,
                        'rarete_pokemon' : '%'+pRarete+'%',
                        'supertype_pokemon' : pSuperType
                    }
                )        
             
                except Exception:
                    abort(500,"Le serveur a rencontré une erreur.")
                resultat = curseur.fetchall()
                return resultat     
def rechercher_nom(conn, pNom,id_collectionneur):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute("SELECT ci.id,ci.id_collectionneur, " 
                "ci.card_id, ci.`condition`, ci.cost, ci.status, ci.photo, " 
                "pc.name, pc.set_num, pc.types, pc.rarity "
                "FROM collection_items ci "
                "JOIN pokemon_card pc ON pc.id = ci.card_id "+
                "where pc.name like %(nom_pokemon)s "
                "AND ci.id_collectionneur != %(id_collectionneur)s "
                "AND ci.status like 'disponible' "+
                "order by pc.name "+
                "LIMIT 50",
            {
                'nom_pokemon': '%'+pNom+'%',
                'id_collectionneur' : id_collectionneur  
            }
        )        
        
        except Exception:
            abort(500,"Le serveur a rencontré une erreur.")
        resultat = curseur.fetchall()
        return resultat 


def collection_recherche(conn, nom_carte, id_collectionneur):
    with conn.get_curseur() as curseur: 
        try:      
            curseur.execute("SELECT ci.id, ci.`condition`, ci.cost, ci.status, ci.added_date, "
                "ci.photo, ci.id_collectionneur, pc.name, pc.set_num, pc.types, pc.rarity "
                "FROM collection_items ci "
                "JOIN collectionneurs c ON c.id = ci.id_collectionneur "
                "JOIN pokemon_card pc ON pc.id = ci.card_id "
                "WHERE c.id = %(id)s "
                "AND pc.name LIKE %(carte)s "
                "AND ci.status != 'inactif' "
                "ORDER BY ci.added_date DESC",
                {
                    'id': id_collectionneur,
                    'carte' : '%'+nom_carte+'%'
                }
            )
        except Exception:
            abort(500,"Le serveur a rencontré une erreur.")
        resultat = curseur.fetchall()
        return resultat 

         

def afficher_detail(conn,id):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute("SELECT pc.*, ci.id AS id_item, ci.id_collectionneur, ci.added_date, "
                "ci.`condition`, ci.cost, ci.status, ci.photo "
                "FROM collection_items ci "
                "JOIN pokemon_card pc ON pc.id = ci.card_id "
                "WHERE ci.id = %(id_coll)s",
            {
                'id_coll': id
            })
        except Exception:
            abort(500,"Le serveur a rencontré une erreur.")
        resultat = curseur.fetchone()
        return resultat

     

def modifier(conn,id_coll,condition_pokemon,cout_pokemon,statut_pokemon,src):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute("UPDATE collection_items "
            "SET status = %(pokemon_status)s, "
            "cost = %(pokemon_cout)s, "
            "`condition` = %(pokemon_condition)s, " 
            "photo = %(photo_src)s "
            "WHERE id = %(id_coll)s ",
            {
                'id_coll' : id_coll,
                'pokemon_condition' : condition_pokemon,
                'pokemon_cout' : cout_pokemon,
                'pokemon_status' : statut_pokemon,
                'photo_src' : src
            }
            )
        except Exception:
            abort(500,"Le serveur a rencontré une erreur.")

def selectionner(conn, id_coll):
    try:
        with conn.get_curseur() as curseur:
            curseur.execute("select pc.name, ci.added_date, ci.`condition`, ci.cost, ci.photo, ci.id "
                "from collection_items ci "
                "join pokemon_card pc on pc.id = ci.card_id "
                "where ci.id = %(id_coll)s ",
                {
                    'id_coll': id_coll
                }
            )
            resultat = curseur.fetchone()
            return resultat
    except Exception:
        abort(500, "Le serveur a rencontré une erreur")

def selectionner_carte(conn,id_carte):
    try:
        with conn.get_curseur() as curseur:
            curseur.execute("select id, name, set_num, types, supertype ,rarity "
                "from  pokemon_card "
                "where id = %(id_carte)s ",
                {
                    'id_carte': id_carte
                }
            )
            resultat = curseur.fetchone()
            return resultat
    except Exception:
        abort(500, "Le serveur a rencontré une erreur")



def ajouter(conn,id,id_collectionneur,condition_pokemon,cout_pokemon,statut_pokemon,src):
       with conn.get_curseur() as curseur:
            try:
                curseur.execute("INSERT INTO collection_items (`id_collectionneur`,`card_id`, `condition`, `cost`, `status`,`photo`) "
                "VALUES(%(id_collectionneur)s,%(card_id)s, %(condition)s, %(cout)s, %(status)s,%(src)s)",
                {
                    'id_collectionneur': id_collectionneur,
                    'card_id' : id,
                    'condition' : condition_pokemon,
                    'cout' : cout_pokemon,
                    'status' : statut_pokemon,
                    'src' : src
                }
            )
            except Exception as e:
                abort(500, "Le serveur a rencontré une erreur")



def trouver_utilisateur(conn,courriel,mdp_hash):
    with conn.get_curseur() as curseur:
        curseur.execute("SELECT * from collectionneurs " 
        "WHERE courriel = %(courriel)s "
        "AND mot_de_passe = %(mdp_hash)s",
        {
            'courriel' : courriel, 
            'mdp_hash' : mdp_hash
        }
        )
        return curseur.fetchone()

def trouver_courriel(conn,courriel_utilisateur):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute("SELECT * from collectionneurs " 
            "where courriel = %(courriel)s",
            {
                'courriel' : courriel_utilisateur  
            }
            )
            return curseur.fetchone()
        except Exception :
            abort(500,"Le serveur a rencontré une erreur")
def creer_compte(conn,courriel,mdp_hash):
    with conn.get_curseur() as curseur:
        curseur.execute("INSERT INTO collectionneurs (`courriel`,`mot_de_passe`,`credit`)"
        "VALUES(%(courriel)s, %(mdp_hash)s, 100)",
        {
            'courriel': courriel,
            'mdp_hash': mdp_hash
        })

def lister_utilisateur(conn):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute("SELECT * from collectionneurs WHERE estactif = true")
            utilisateur = curseur.fetchall()
            return utilisateur
        except Exception :
            abort(500,"Le serveur a rencontré une erreur")

def cartes_utilisateur(conn,courriel):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute( "SELECT ci.id, ci.`condition`, ci.cost, ci.status, ci.added_date, ci.photo, c.courriel, "
            "pc.name, pc.set_num, pc.types, pc.rarity "
            "FROM collection_items ci "
            "JOIN collectionneurs c ON c.id = ci.id_collectionneur "
            "JOIN pokemon_card pc ON pc.id = ci.card_id "
            "WHERE c.courriel = %(courriel)s ORDER BY ci.added_date DESC",
            {
                'courriel': courriel
            }
            )
            informations = curseur.fetchall()
            return informations
        except Exception :
            abort(500,"Le serveur a rencontré une erreur")

def obtenir_credit(conn, courriel):
    with conn.get_curseur() as curseur:
        curseur.execute(
            "SELECT credit FROM collectionneurs WHERE courriel = %(courriel)s",
            {
                'courriel': courriel
            }
        )
        resultat = curseur.fetchone()
        return resultat['credit']

def modifier_credit(conn, credit, courriel):
    try :
        with conn.get_curseur() as curseur:
            curseur.execute(
                "UPDATE collectionneurs SET credit = %(credit)s WHERE courriel = %(courriel)s",
                {
                    'credit' : credit,
                    'courriel': courriel
                }
            )
    except Exception:
        abort(500,"Le serveur a rencontré une erreur")

def modifier_statut_offre(conn,id, statut):
    try :
        with conn.get_curseur() as curseur:
            curseur.execute("UPDATE offres SET statut = %(statut)s "
                "WHERE id = %(id_offre)s AND statut = 'en attente'",
                {
                    'statut': statut, 
                    'id_offre': id
                }
            )
    except Exception:
        abort(500,"Le serveur a rencontré une erreur") 

def modifier_proprietaire(conn,id_item,id_nouv_proprio):
    try:
        with conn.get_curseur() as curseur:
            curseur.execute(
                "UPDATE collection_items "
                "SET id_collectionneur = %(id_nouveau)s "
                "WHERE id = %(id_item)s",
                {
                    'id_nouveau': id_nouv_proprio, 
                    'id_item': id_item
                }
            )
    except Exception:
        abort(500,"Le serveur a rencontré une erreur")

def obtenirOffres(conn, id):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute(
                    "select o.prix_offert, o.id_elem_collection, o.id_collectionneur, c.courriel from offres o "
                    "join collectionneurs c on c.id = o.id_collectionneur "
                    "where o.id = %(id_offre)s",
                    {
                        'id_offre' : id
                    }
                )
            resultat = curseur.fetchone()
            return resultat
        except Exception:
            abort(500,"Le serveur a rencontré une erreur")

def offreCarteAjouter(conn, id):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute("select ci.id, pc.name, ci.cost, ci.status, ci.id_collectionneur,ci.photo, c.courriel "
                "from collection_items ci "
                "join pokemon_card pc on pc.id = ci.card_id " 
                "join collectionneurs c on c.id = ci.id_collectionneur "
                "where ci.id = %(id_item)s",
                {
                    'id_item' : id
                }
            )  
            resultat = curseur.fetchone()
            return resultat
        except Exception:
            abort(500,"Le serveur a rencontré une erreur")
                        
def lister_offre(conn,id_collectionneur):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute("select o.id, o.prix_offert, o.`date`, o.statut,pc.name,c.courriel "
                "from offres o JOIN collection_items ci ON ci.id = o.id_elem_collection "
                "join pokemon_card pc ON pc.id = ci.card_id "
                " join collectionneurs c ON c.id = o.id_collectionneur "
                " where o.statut = 'en attente' "
                "and ci.id_collectionneur = %(id_collectionneur)s",
                {
                    'id_collectionneur' : id_collectionneur
                }
            )
            resulat = curseur.fetchall()
            return resulat
        except Exception:
            abort(500,"Le serveur a rencontré une erreur")

def ajouterOffre(conn, id_item, id_collectionneur, montant):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute("insert into offres (`id_elem_collection`, `id_collectionneur`, `prix_offert`) "
                "values(%(id_item)s,%(collectionneur_id)s,%(montant_collectionneur)s)",
                {
                    'id_item' : id_item,
                    'collectionneur_id' : id_collectionneur,
                    'montant_collectionneur' : montant
                }
            )
        except Exception:
            abort(500,"Le serveur a rencontré une erreur")

def desactiver_compte(conn,courriel):
    try :
        with conn.get_curseur() as curseur:
            curseur.execute("UPDATE collectionneurs SET estactif = false "
                "WHERE courriel = %(courriel)s ",
                {
                    'courriel': courriel
                }
            )
    except Exception:
        abort(500,"Le serveur a rencontré une erreur")

def  desactiver_carte(conn, id_carte , id_collectionneur):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute("UPDATE collection_items "
            "SET status = 'inactif' "                 
            "WHERE id = %(id_pokemon)s "
            "AND id_collectionneur = %(id_utilisateur)s",          
            {
                'id_utilisateur' : id_collectionneur,
                'id_pokemon' : id_carte
            }
            )
        except Exception:
            abort(500,"Le serveur a rencontré une erreur")


def lister_carte_collection(conn, id_collectionneur):
    with conn.get_curseur() as curseur:
        try:
            curseur.execute("SELECT * from collection_items " 
            "AND ci.status != 'inactif' " 
            "AND id_collectionneur = %(id_collectionneur)s", 
            {
                'id_collectionneur': id_collectionneur
            })
            return curseur.fetchall()
        except Exception :
            abort(500,"Le serveur a rencontré une erreur")

