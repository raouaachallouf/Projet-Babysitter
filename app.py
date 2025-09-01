from flask import Flask, request, jsonify
from flask_cors import CORS
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import ssl

# Configuration SSL pour éviter les problèmes lors du téléchargement NLTK
ssl._create_default_https_context = ssl._create_unverified_context

# Télécharger les données NLTK nécessaires
def download_nltk_data():
    required_packages = ['punkt', 'wordnet', 'omw-1.4']
    for package in required_packages:
        try:
            nltk.data.find(package)
            print(f"{package} est déjà installé.")
        except LookupError:
            print(f"Téléchargement de {package}...")
            nltk.download(package, quiet=True)
            print(f"{package} téléchargé.")

print("Vérification des données NLTK...")
download_nltk_data()

app = Flask(__name__)
CORS(app)

# Corpus de données
corpus = """
Bonjour, comment allez-vous ?
Je vais bien, merci.
Quel est votre nom ?
Je suis une assistante virtuelle pour trouver une babysitter.
Comment fonctionnez-vous ?
Je réponds à vos questions concernant nos services de babysitting.
Que savez-vous faire ?
Je peux vous aider à trouver une babysitter, connaître nos tarifs, et prendre rendez-vous.
Comment trouver une babysitter ?
Vous pouvez consulter notre page "Nos Babysitters" pour voir les profils disponibles.
Quels sont vos tarifs ?
Nos tarifs varient entre 10 et 15€ de l'heure selon l'expérience de la babysitter.
Comment prendre rendez-vous ?
Rendez-vous sur notre page "Rendez-vous" pour planifier une rencontre avec une babysitter.
Quelles sont les qualifications de vos babysitters ?
Toutes nos babysitters sont certifiées avec au moins 2 ans d'expérience.
Proposez-vous des services de garde d'urgence ?
Oui, nous avons un service de garde d'urgence disponible 7j/7.
Quels âges d'enfants gardez-vous ?
Nous gardons des enfants de 6 mois à 12 ans.
Acceptez-vous les enfants avec des besoins spécifiques ?
Oui, certaines de nos babysitters sont formées pour s'occuper d'enfants avec des besoins spécifiques.
Au revoir.
À bientôt ! N'hésitez pas si vous avez d'autres questions.
"""

# Tokenization NLTK avec fallback
try:
    sent_tokens = nltk.sent_tokenize(corpus)
    print("Tokenization NLTK réussie.")
except Exception as e:
    print(f"Erreur tokenization NLTK: {e}")
    sent_tokens = [line.strip() for line in corpus.split('\n') if line.strip()]
    print("Utilisation du fallback de tokenization.")

# Fonction chatbot
def chatbot_response(user_input):
    user_input = user_input.lower()
    
    # Réponses prédéfinies
    responses = {
        'bonjour': 'Bonjour ! Comment puis-je vous aider avec nos services de babysitting ?',
        'salut': 'Salut ! Je suis là pour vous aider à trouver une babysitter.',
        'hello': 'Hello ! Comment puis-je vous assister aujourd\'hui ?',
        'coucou': 'Coucou ! Je suis votre assistante virtuelle pour les services de babysitting.',
        'merci': 'Je vous en prie ! N\'hésitez pas si vous avez d\'autres questions.',
        'au revoir': 'Au revoir ! À bientôt pour vos besoins de garde d\'enfants.',
        'bye': 'Bye ! N\'hésitez pas à revenir si vous avez besoin d\'aide.',
        'tarif': 'Nos tarifs varient entre 10 et 15€ de l\'heure selon l\'expérience de la babysitter.',
        'prix': 'Nos prix sont entre 10 et 15€ de l\'heure, selon la qualification de la babysitter.',
        'disponibilité': 'Vous pouvez consulter la disponibilité des babysitters sur notre page "Nos Babysitters".',
        'qualification': 'Toutes nos babysitters sont certifiées avec au moins 2 ans d\'expérience.',
        'urgence': 'Oui, nous proposons un service de garde d\'urgence disponible 7j/7.',
        'âge': 'Nous gardons des enfants de 6 mois à 12 ans.',
        'besoins spécifiques': 'Oui, certaines de nos babysitters sont formées pour les enfants avec des besoins spécifiques.'
    }
    
    # Correspondance par mot-clé
    for keyword, response in responses.items():
        if keyword in user_input:
            return response
    
    # TF-IDF fallback si aucune correspondance
    try:
        all_texts = sent_tokens + [user_input]
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(all_texts)
        cosine_similarities = cosine_similarity(tfidf_matrix[-1], tfidf_matrix)
        idx = cosine_similarities.argsort()[0][-2]
        return all_texts[idx]
    except Exception as e:
        print(f"Erreur TF-IDF: {e}")
        return "Désolé, je ne comprends pas. Pouvez-vous reformuler votre question concernant nos services de babysitting ?"

# Routes Flask
@app.route('/')
def home():
    return "Serveur de chatbot Babysitter en fonctionnement!"

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json(force=True, silent=True)
        if not data:
            return jsonify({"response": "Données JSON invalides."})
        
        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({"response": "Je n'ai pas reçu de message."})
        
        response = chatbot_response(user_message)
        return jsonify({"response": response})
    
    except Exception as e:
        print(f"Erreur route /chat: {e}")
        return jsonify({"response": "Désolé, une erreur s'est produite. Veuillez réessayer."})

if __name__ == '__main__':
    print("Démarrage du serveur Flask...")
    app.run(debug=True, host='127.0.0.1', port=5000)
