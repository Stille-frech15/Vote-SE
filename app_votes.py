import streamlit as st
import csv
import json
import os
from datetime import datetime

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="Vote Semaine de Fête", page_icon="🎓", layout="centered")

FICHIER_CSV = "votes_enregistres.csv"
FICHIER_SUJETS = "sujets_config.json"
MOT_DE_PASSE_ADMIN = "admin2026"  # Tu peux changer ce mot de passe ici

# --- FONCTIONS DE GESTION DES SUJETS (JSON) ---
def charger_sujets():
    """Charge la liste des sujets configurés par l'admin."""
    if not os.path.exists(FICHIER_SUJETS):
        sujets_par_defaut = [
            "Soirée Gala & Tapis Rouge",
            "Tournoi de Jeux Vidéo & E-sport",
            "Journée Culturelle & Défilé de Mode"
        ]
        sauvegarder_sujets(sujets_par_defaut)
        return sujets_par_defaut
    with open(FICHIER_SUJETS, mode="r", encoding="utf-8") as f:
        return json.load(f)

def sauvegarder_sujets(liste_sujets):
    """Enregistre la liste mise à jour des sujets."""
    with open(FICHIER_SUJETS, mode="w", encoding="utf-8") as f:
        json.dump(liste_sujets, f, ensure_ascii=False, indent=4)

# --- FONCTIONS DE GESTION DES VOTES (CSV) ---
def initialiser_fichier_votes():
    """Crée le fichier CSV avec les en-têtes s'il n'existe pas."""
    if not os.path.exists(FICHIER_CSV):
        with open(FICHIER_CSV, mode="w", newline="", encoding="utf-8") as fichier:
            writer = csv.writer(fichier)
            writer.writerow(["Matricule", "Sujet_Choisi", "Date_Heure"])

def charger_votes():
    """Lit le fichier CSV et retourne la liste des votes."""
    initialiser_fichier_votes()
    votes = []
    with open(FICHIER_CSV, mode="r", encoding="utf-8") as fichier:
        reader = csv.DictReader(fichier)
        for ligne in reader:
            votes.append(ligne)
    return votes

def sauvegarder_vote(matricule, sujet):
    """Ajoute un nouveau vote dans le fichier CSV."""
    initialiser_fichier_votes()
    maintenant = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(FICHIER_CSV, mode="a", newline="", encoding="utf-8") as fichier:
        writer = csv.writer(fichier)
        writer.writerow([matricule, sujet, maintenant])

def reinitialiser_votes():
    """Efface tous les votes enregistrés."""
    with open(FICHIER_CSV, mode="w", newline="", encoding="utf-8") as fichier:
        writer = csv.writer(fichier)
        writer.writerow(["Matricule", "Sujet_Choisi", "Date_Heure"])

# --- CHARGEMENT DES DONNÉES ---
sujets_actuels = charger_sujets()
donnees_votes = charger_votes()
matricules_deja_votes = {v["Matricule"] for v in donnees_votes}

# --- INTERFACE PRINCIPALE ---
st.title("🎓 Vote : Semaine de Fête Étudiante")
st.write("Participez au choix du thème principal de notre événement !")

menu = st.sidebar.radio("Navigation", ["🗳️ Voter", "🔒 Espace Administrateur"])

# ==========================================
# PAGE 1 : ESPACE DE VOTE ÉTUDIANT
# ==========================================
if menu == "🗳️ Voter":
    st.subheader("Exprimez votre choix")

    if not sujets_actuels:
        st.warning("⚠️ Aucun sujet n'est encore disponible pour le vote. Veuillez patienter que l'administrateur les ajoute.")
    else:
        with st.form("formulaire_vote", clear_on_submit=True):
            matricule = st.text_input("Votre numéro de matricule (ou Nom complet) :").strip().upper()
            choix_sujet = st.radio("Sélectionnez votre sujet préféré :", sujets_actuels)
            bouton_valider = st.form_submit_button("✅ Valider mon vote")

            if bouton_valider:
                if not matricule:
                    st.error("❌ Veuillez entrer votre matricule avant de voter.")
                elif matricule in matricules_deja_votes:
                    st.warning(f"⚠️ Le matricule **{matricule}** a déjà enregistré un vote !")
                else:
                    sauvegarder_vote(matricule, choix_sujet)
                    st.success(f"🎉 Merci ! Votre vote pour **{choix_sujet}** a bien été enregistré.")
                    st.balloons()
                    st.rerun()

    st.info(f"📊 Nombre total de participants jusqu'à présent : **{len(donnees_votes)}**")

# ==========================================
# PAGE 2 : ESPACE ADMINISTRATEUR (PROTÉGÉ)
# ==========================================
elif menu == "🔒 Espace Administrateur":
    st.subheader("Gestion & Résultats (Accès Organisateurs)")
    
    mot_de_passe = st.text_input("Entrez le mot de passe administrateur :", type="password")
    
    if mot_de_passe == MOT_DE_PASSE_ADMIN:
        st.success("Accès autorisé 🔓")

        # Création de deux onglets dans l'espace admin
        onglet_sujets, onglet_resultats = st.tabs(["📝 Gérer les sujets", "📊 Voir les résultats"])

        # --- ONGLET 1 : REMPLIR / MODIFIER LES SUJETS ---
        with onglet_sujets:
            st.write("### Ajouter un nouveau sujet")
            with st.form("ajout_sujet", clear_on_submit=True):
                nouveau_sujet = st.text_input("Intitulé du sujet (ex: Journée Culturelle)").strip()
                if st.form_submit_button("➕ Ajouter le sujet"):
                    if nouveau_sujet and nouveau_sujet not in sujets_actuels:
                        sujets_actuels.append(nouveau_sujet)
                        sauvegarder_sujets(sujets_actuels)
                        st.success(f"Sujet '{nouveau_sujet}' ajouté !")
                        st.rerun()
                    elif nouveau_sujet in sujets_actuels:
                        st.warning("Ce sujet existe déjà dans la liste.")
                    else:
                        st.error("Veuillez saisir un nom de sujet valide.")

            st.divider()
            st.write("### Liste des sujets actuels")
            if sujets_actuels:
                for i, sujet in enumerate(sujets_actuels):
                    col1, col2 = st.columns([4, 1])
                    col1.write(f"**{i+1}.** {sujet}")
                    if col2.button("🗑️", key=f"del_{i}", help="Supprimer ce sujet"):
                        sujets_actuels.pop(i)
                        sauvegarder_sujets(sujets_actuels)
                        st.rerun()
            else:
                st.info("La liste des sujets est actuellement vide.")

        # --- ONGLET 2 : RÉSULTATS & EXPORT ---
        with onglet_resultats:
            total = len(donnees_votes)
            st.metric("Total des votes enregistrés", total)
            
            if total > 0:
                compteur = {sujet: 0 for sujet in sujets_actuels}
                for vote in donnees_votes:
                    s = vote["Sujet_Choisi"]
                    compteur[s] = compteur.get(s, 0) + 1
                
                st.write("### Classement en direct")
                sujets_tries = sorted(compteur.items(), key=lambda x: x[1], reverse=True)
                
                for sujet, nb_voix in sujets_tries:
                    pourcentage = (nb_voix / total) * 100
                    st.write(f"**{sujet}** : {nb_voix} voix ({pourcentage:.1f}%)")
                    st.progress(pourcentage / 100)
                
                gagnant, max_voix = sujets_tries[0]
                st.success(f"🏆 Sujet en tête : **{gagnant}** avec {max_voix} voix !")
                
                st.divider()
                col_dl, col_reset = st.columns(2)
                
                with col_dl:
                    with open(FICHIER_CSV, "rb") as f:
                        st.download_button(
                            label="📥 Télécharger les votes (CSV)",
                            data=f,
                            file_name="resultats_votes_fete.csv",
                            mime="text/csv"
                        )
                with col_reset:
                    if st.button("🔄 Réinitialiser tous les votes"):
                        reinitialiser_votes()
                        st.warning("Tous les votes ont été effacés.")
                        st.rerun()
            else:
                st.info("Aucun vote n'a encore été enregistré.")
            
    elif mot_de_passe != "":
        st.error("❌ Mot de passe incorrect.")
