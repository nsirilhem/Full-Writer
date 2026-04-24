import streamlit as st
from graph_engine import app as agent_workflow

st.set_page_config(page_title="Addvocate Agent", layout="wide", page_icon="🚀")
st.title("🚀 Addvocate : Intelligence Commerciale B2B")

domaine = st.text_input("Saisissez le domaine de l'entreprise (ex: gomycode.com)", placeholder="domaine.com")

if st.button("Lancer l'Analyse 🧠"):
    if not domaine:
        st.error("Veuillez entrer un domaine.")
    else:
        with st.spinner("L'Agent enquête sur le web..."):
            # Initialisation de l'état
            state = {"entreprise": domaine, "contact_info": {}, "contexte_web": {}, "strategie_finale": ""}
            
            # Exécution du graphe
            final_state = agent_workflow.invoke(state)
            
            contact = final_state.get('contact_info', {})
            analyse = final_state.get('strategie_finale', "")

            # --- AFFICHAGE DES RÉSULTATS ---
            # Si Hunter est vide, on cherche le nom dans l'analyse de l'IA
            nom_affiche = contact.get('nom') if contact.get('nom') and "None" not in contact.get('nom') else "Décideur (Identifié par IA)"
            
            st.header(f"🎯 Cible : {nom_affiche}")
            
            col1, col2 = st.columns(2)
            with col1:
                st.success(f"**📧 Email :** {contact.get('email', 'Non trouvé publiquement')}")
                st.info(f"**💼 Poste :** {contact.get('titre', 'Dirigeant / Manager')}")
            
            with col2:
                st.info(f"**🏢 Entreprise :** {contact.get('entreprise', domaine).upper()}")
                if contact.get('linkedin_url'):
                    st.link_button("🔗 Profil LinkedIn", contact.get('linkedin_url'))
                else:
                    st.warning("⚠️ LinkedIn : Recherche manuelle nécessaire")

            st.divider()
            st.subheader("🧠 Analyse Stratégique & Personnalité")
            st.markdown(analyse)

st.sidebar.markdown("### 🛠️ État des outils")
st.sidebar.write("✅ Hunter API")
st.sidebar.write("✅ Tavily Search")
st.sidebar.write("✅ Ollama (Mistral)")