"""Test de bout en bout de l'API (sans framework de test) : python tests/smoke_test.py"""
import os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["ALLOWED_EMAIL_DOMAIN"] = "emi.ac.ma"
os.environ["ADMIN_EMAILS"] = "admin@emi.ac.ma"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

OK = 0


def verifie(condition, libelle):
    global OK
    print(("OK   " if condition else "ECHEC"), libelle)
    if not condition:
        sys.exit(1)
    OK += 1


def compte(c, nom, email, mdp="motdepasse1"):
    r = c.post("/auth/inscription", json={"nom": nom, "email": email, "mot_de_passe": mdp})
    assert r.status_code == 201, r.text
    t = c.post("/auth/connexion", json={"email": email, "mot_de_passe": mdp}).json()["access_token"]
    return {"Authorization": f"Bearer {t}"}


with TestClient(app) as c:
    # US-01 : comptes
    r = c.post("/auth/inscription", json={"nom": "Eve", "email": "eve@gmail.com", "mot_de_passe": "motdepasse1"})
    verifie(r.status_code == 422, "adresse hors école refusée")
    cond = compte(c, "Youssef", "youssef@emi.ac.ma")
    verifie(c.post("/auth/inscription", json={"nom": "Y2", "email": "youssef@emi.ac.ma", "mot_de_passe": "motdepasse1"}).status_code == 409, "e-mail déjà utilisé refusé")
    verifie(c.post("/auth/connexion", json={"email": "youssef@emi.ac.ma", "mot_de_passe": "mauvais123"}).status_code == 401, "mauvais mot de passe refusé")
    verifie(c.get("/auth/moi", headers=cond).json()["email"] == "youssef@emi.ac.ma", "jeton JWT accepté")
    verifie("telephone" not in c.get("/auth/moi", headers=cond).json(), "téléphone non exposé")
    verifie(c.post("/trajets", json={}).status_code == 401, "publication sans connexion refusée")

    # US-02 : publication
    demain = (datetime.now() + timedelta(days=1)).replace(hour=17, minute=30, second=0, microsecond=0)
    base = {"ville_depart": "Rabat", "destination": "Casablanca", "date_heure": demain.isoformat(), "nb_places": 2, "prix": 50}
    verifie(c.post("/trajets", json={**base, "date_heure": (datetime.now() - timedelta(days=1)).isoformat()}, headers=cond).status_code == 422, "date passée refusée")
    verifie(c.post("/trajets", json={**base, "nb_places": 0}, headers=cond).status_code == 422, "0 place refusée")
    t = c.post("/trajets", json=base, headers=cond); verifie(t.status_code == 201 and t.json()["places_restantes"] == 2, "trajet publié")
    tid = t.json()["id"]
    pas1 = compte(c, "Sara", "sara@emi.ac.ma"); pas2 = compte(c, "Omar", "omar@emi.ac.ma"); pas3 = compte(c, "Lina", "lina@emi.ac.ma")

    # US-03 : recherche
    verifie(len(c.get("/trajets", params={"destination": "casablanca", "date": demain.date().isoformat()}).json()) == 1, "recherche par destination et date")
    verifie(len(c.get("/trajets", params={"destination": "Fès"}).json()) == 0, "autre destination : aucun résultat")
    verifie(len(c.get("/trajets", params={"date": (demain + timedelta(days=3)).date().isoformat()}).json()) == 0, "autre date : aucun résultat")

    # US-05 : réservation
    verifie(c.post(f"/trajets/{tid}/reservations", headers=cond).status_code == 400, "le conducteur ne réserve pas son trajet")
    verifie(c.post(f"/trajets/{tid}/reservations").status_code == 401, "réservation sans connexion refusée")
    r = c.post(f"/trajets/{tid}/reservations", headers=pas1); verifie(r.status_code == 201 and r.json()["trajet"]["places_restantes"] == 1, "réservation : places restantes diminuées de 1")
    verifie(c.post(f"/trajets/{tid}/reservations", headers=pas1).status_code == 409, "double réservation refusée")
    r2 = c.post(f"/trajets/{tid}/reservations", headers=pas2); verifie(r2.status_code == 201, "2e place réservée")
    verifie(c.post(f"/trajets/{tid}/reservations", headers=pas3).status_code == 409, "trajet complet : réservation refusée")
    verifie(len(c.get("/trajets").json()) == 0, "trajet complet absent de la recherche")

    # US-06 : annulation
    rid = r.json()["id"]
    verifie(c.delete(f"/reservations/{rid}", headers=pas2).status_code == 404, "annulation d'une réservation d'autrui refusée")
    a = c.delete(f"/reservations/{rid}", headers=pas1); verifie(a.status_code == 200 and a.json()["trajet"]["places_restantes"] == 1, "annulation : place restituée")
    verifie(c.delete(f"/reservations/{rid}", headers=pas1).status_code == 409, "double annulation refusée")
    verifie(len(c.get("/trajets").json()) == 1, "place de nouveau visible dans la recherche")
    verifie(len(c.get("/reservations", headers=pas1).json()) == 1, "liste « Mes réservations »")

    # ENF-07 : réservations simultanées sur la dernière place
    t2 = c.post("/trajets", json={**base, "nb_places": 1, "destination": "Fès"}, headers=cond).json()["id"]
    jetons = [compte(c, f"Eleve{i}", f"eleve{i}@emi.ac.ma") for i in range(12)]

    def tente(h):
        with TestClient(app) as cl:
            return cl.post(f"/trajets/{t2}/reservations", headers=h).status_code

    with ThreadPoolExecutor(max_workers=12) as ex:
        codes = list(ex.map(tente, jetons))
    verifie(codes.count(201) == 1 and codes.count(409) == 11, f"12 demandes simultanées, 1 seule place : {codes.count(201)} réussite, {codes.count(409)} refus")
    final = c.get("/trajets", params={"destination": "Fès"}).json()
    verifie(final == [], "aucune surréservation : trajet complet")

    # ---------------- Sprint 2 ----------------
    verifie(c.put("/profil", json={"nom": "Youssef B.", "telephone": "abc"}, headers=cond).status_code == 422, "US-11 : téléphone invalide refusé")
    r = c.put("/profil", json={"nom": "Youssef Benali", "ville_origine": "Rabat", "telephone": "+212600000000"}, headers=cond)
    verifie(r.status_code == 200 and r.json()["nom"] == "Youssef Benali" and r.json()["email"] == "youssef@emi.ac.ma", "US-11 : profil modifié, e-mail inchangé")

    t3 = c.post("/trajets", json={**base, "destination": "Tanger", "nb_places": 3}, headers=cond).json()["id"]
    d = c.get(f"/trajets/{t3}", headers=pas1).json()
    verifie(d["conducteur_telephone"] is None and d["places_restantes"] == 3, "US-04 : détail affiché, téléphone masqué sans réservation (ENF-06)")
    c.post(f"/trajets/{t3}/reservations", headers=pas1)
    d = c.get(f"/trajets/{t3}", headers=pas1).json()
    verifie(d["conducteur_telephone"] == "+212600000000" and d["ma_reservation_id"], "ENF-06 : téléphone visible après réservation")
    c.post(f"/trajets/{t3}/reservations", headers=pas2)

    notifs = c.get("/notifications", headers=cond).json()
    verifie(any("a réservé" in x["message"] for x in notifs), "US-10 : conducteur notifié d'une réservation")
    verifie(any("annulé sa réservation" in x["message"] for x in notifs), "US-10 : conducteur notifié d'une annulation")
    verifie(c.get("/notifications/non-lues", headers=cond).json()["non_lues"] >= 3, "US-10 : compteur de notifications non lues")
    c.post("/notifications/lues", headers=cond)
    verifie(c.get("/notifications/non-lues", headers=cond).json()["non_lues"] == 0, "US-10 : tout marquer comme lu")

    p = c.get(f"/trajets/{t3}/passagers", headers=cond)
    verifie(p.status_code == 200 and len(p.json()) == 2 and p.json()[0]["nom"] == "Sara", "US-09 : liste des passagers")
    verifie(c.get(f"/trajets/{t3}/passagers", headers=pas1).status_code == 403, "US-09 : accès refusé à un autre utilisateur")

    verifie(c.put(f"/trajets/{t3}", json=base, headers=cond).status_code == 409, "US-08 : modification refusée avec réservations")
    t4 = c.post("/trajets", json={**base, "destination": "Agadir"}, headers=cond).json()["id"]
    m = c.put(f"/trajets/{t4}", json={**base, "destination": "Marrakech", "nb_places": 4, "prix": 80}, headers=cond)
    verifie(m.status_code == 200 and m.json()["places_restantes"] == 4 and m.json()["destination"] == "Marrakech", "US-08 : modification sans réservation acceptée")
    verifie(c.put(f"/trajets/{t4}", json=base, headers=pas1).status_code == 404, "US-08 : modification par un autre utilisateur refusée")

    verifie(c.delete(f"/trajets/{t3}", headers=pas1).status_code == 404, "US-07 : annulation par un autre utilisateur refusée")
    a = c.delete(f"/trajets/{t3}", headers=cond)
    verifie(a.status_code == 200 and a.json()["statut"] == "annule", "US-07 : trajet annulé par son conducteur")
    verifie(all(x["destination"] != "Tanger" for x in c.get("/trajets").json()), "US-07 : trajet annulé absent de la recherche")
    verifie(c.delete(f"/trajets/{t3}", headers=cond).status_code == 409, "US-07 : double annulation refusée")
    verifie(any("a été annulé par" in x["message"] for x in c.get("/notifications", headers=pas1).json()), "US-07 : passager notifié")
    verifie(any(x["statut"] == "annulee_conducteur" for x in c.get("/reservations", headers=pas2).json()), "US-07 : réservations liées annulées")
    verifie(c.post(f"/trajets/{t3}/reservations", headers=pas3).status_code == 404, "US-07 : plus de réservation possible")

    adm = compte(c, "Admin", "admin@emi.ac.ma")
    verifie(c.get("/auth/moi", headers=adm).json()["role"] == "administrateur", "US-12 : compte administrateur")
    verifie(c.get("/admin/trajets", headers=pas1).status_code == 403, "US-12 : routes d'administration refusées aux élèves")
    verifie(len(c.get("/admin/trajets", headers=adm).json()) >= 4 and len(c.get("/admin/utilisateurs", headers=adm).json()) >= 5, "US-12 : listes des trajets et des comptes")
    verifie(c.delete(f"/admin/trajets/{t4}", headers=adm).status_code == 204, "US-12 : trajet abusif supprimé")
    verifie(all(x["destination"] != "Marrakech" for x in c.get("/trajets").json()), "US-12 : trajet supprimé absent de la recherche")
    idl = [u["id"] for u in c.get("/admin/utilisateurs", headers=adm).json() if u["email"] == "lina@emi.ac.ma"][0]
    verifie(c.delete(f"/admin/utilisateurs/{idl}", headers=adm).status_code == 204, "US-12 : compte abusif supprimé")
    verifie(c.post("/auth/connexion", json={"email": "lina@emi.ac.ma", "mot_de_passe": "motdepasse1"}).status_code == 401, "US-12 : le compte supprimé ne peut plus se connecter")
    idc = [u["id"] for u in c.get("/admin/utilisateurs", headers=adm).json() if u["email"] == "youssef@emi.ac.ma"][0]
    verifie(c.delete(f"/admin/utilisateurs/{idc}", headers=adm).status_code == 204, "US-12 : compte conducteur supprimé avec ses trajets")
    verifie(c.get("/trajets").json() == [], "US-12 : plus aucun trajet orphelin")

print(f"\n{OK} vérifications réussies")
