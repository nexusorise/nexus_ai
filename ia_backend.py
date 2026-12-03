from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI

app = Flask(__name__)
CORS(app)  # Habilita CORS para permitir a comunicação com o frontend

# Inicializa o cliente OpenAI
client = OpenAI(
    api_key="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"  # Substitua pela sua chave da API quando for testar
)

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