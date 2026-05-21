from flask import Flask, jsonify, request, send_from_directory
import os

app = Flask(__name__, static_folder='html', static_url_path='')

@app.route('/')
def home():
    return app.send_static_file('index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('html', path)

@app.route('/api/contact', methods=['POST'])
def contact():
    data = request.get_json(silent=True) or {}
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    message = data.get('message', '').strip()

    if not name or not email or not message:
        return jsonify({
            'status': 'error',
            'message': 'Por favor, preencha todos os campos.'
        }), 400

    app.logger.info('Contato recebido: %s <%s> — %s', name, email, message)
    return jsonify({
        'status': 'success',
        'message': 'Mensagem enviada com sucesso!'
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
