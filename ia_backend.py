from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
import requests

app = Flask(__name__)
CORS(app)  # Habilita CORS para permitir a comunicação com o frontend

# Inicializa o cliente OpenAI
client = OpenAI(
    api_key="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"  # Substitua pela sua chave da API quando for testar
)

FIREBASE_URL = "https://nexusai-f797d-default-rtdb.firebaseio.com"


def gerar_proximo_id(users_existentes):
  """Calcula o próximo ID no formato aa001 até zz999."""
  if not users_existentes:
    return "aa001"

  # Encontra todos os IDs existentes que seguem o padrão (ex: aa001, ab042, etc.)
  ids = [
      uid
      for uid in users_existentes.keys()
      if len(uid) == 5 and uid[:2].isalpha() and uid[2:].isdigit()
  ]

  if not ids:
    return "aa001"

  # Ordena para pegar o último ID gerado
  ultimo_id = sorted(ids)[-1]

  letras = ultimo_id[:2]
  numero = int(ultimo_id[2:])

  # Incrementa o número ou as letras
  if numero < 999:
    numero += 1
  else:
    numero = 1
    # Lógica simples para avançar as letras de 'aa' até 'zz'
    l1, l2 = letras[0], letras[1]
    if l2 < "z":
      l2 = chr(ord(l2) + 1)
    else:
      l2 = "a"
      if l1 < "z":
        l1 = chr(ord(l1) + 1)
      else:
        return None  # Atingiu o limite máximo de zz999

    letras = f"{l1}{l2}"

  return f"{letras}{numero:03d}"


@app.route("/api/register", methods=["POST"])
def register():
  data = request.get_json()
  name = data.get("name")
  email = data.get("email")
  password = data.get("password")

  if not name or not email or not password:
    return jsonify({"error": "Dados incompletos."}), 400

  # Buscar utilizadores existentes para verificar o e-mail e gerar o ID
  response = requests.get(f"{FIREBASE_URL}/users.json")
  existing_users = response.json() or {}

  # Verifica se o e-mail já existe
  for user_id, user_data in existing_users.items():
    if isinstance(user_data, dict) and user_data.get("email") == email:
      return jsonify({"error": "Este e-mail já está registado."}), 400

  # Gera o próximo ID personalizado (ex: aa001)
  novo_id = gerar_proximo_id(existing_users)

  if not novo_id:
    return (
        jsonify({
            "error": "Limite máximo de utilizadores (zz999) atingido."
        }),
        500,
    )

  # Dados do novo utilizador
  novo_usuario = {
      "id": novo_id,
      "name": name,
      "email": email,
      "password": password,  # Lembre-se de usar hash em produção
  }

  # Usamos PUT para salvar diretamente no caminho com o ID personalizado
  put_response = requests.put(
      f"{FIREBASE_URL}/users/{novo_id}.json", json=novo_usuario
  )

  if put_response.status_code == 200:
    return (
        jsonify({
            "message": "Utilizador criado com sucesso!",
            "userId": novo_id,
        }),
        201,
    )
  else:
    return jsonify({"error": "Erro ao comunicar com a base de dados."}), 500


@app.route("/api/login", methods=["POST"])
def login():
  data = request.get_json()
  email = data.get("email")
  password = data.get("password")

  if not email or not password:
    return jsonify({"error": "Preenche o e-mail e a palavra-passe."}), 400

  response = requests.get(f"{FIREBASE_URL}/users.json")
  users = response.json()

  if not users:
    return jsonify({"error": "Utilizador não encontrado."}), 404

  user_found = None
  for user_id, user_data in users.items():
    if (
        isinstance(user_data, dict)
        and user_data.get("email") == email
        and user_data.get("password") == password
    ):
      user_found = user_data
      break

  if user_found:
    return (
        jsonify({
            "message": "Login bem-sucedido!",
            "userId": user_found.get("id"),
            "email": email,
        }),
        200,
    )
  else:
    return jsonify({"error": "E-mail ou palavra-passe incorretos."}), 401
#####
########################################################
@app.route('/api/ask', methods=['POST'])
def ask_ai():
    try:
        data = request.get_json()
        pergunta = data.get('pergunta', '')
        
        if not pergunta:
            return jsonify({'error': 'Nenhuma pergunta fornecida.'}), 400

        # Chamada adaptada com o modelo e instruções solicitadas
        response = client.responses.create(
            model="gpt-6-luna",
            input=f"A partir de agora responde em português todo, as resposta devem ser bem compostas e completas, ivita dar conteudos resumido a menôs que sejá pedido, nunca menciones que és o chat gpt ou que és uma api gpt, caso te perguntem diz que és a nexus Ai a inteligecia Artificial oficial da nexus rise baseado no modelo gpt 6,  a pergunta é : {pergunta}",
            store=True,
        )

        resposta_texto = response.output_text
        return jsonify({'resposta': resposta_texto})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
