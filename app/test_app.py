import pytest
import sys
import os

# Ensure app directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app
from database import db
from models.usuario import Usuario
from models.tarefa import Tarefa

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_cadastro_usuario(client):
    response = client.post('/api/usuarios/cadastro', json={
        'username': 'testuser',
        'password': 'testpassword'
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data['message'] == 'Usuário criado com sucesso'

def test_cadastro_usuario_duplicado(client):
    client.post('/api/usuarios/cadastro', json={
        'username': 'testuser',
        'password': 'testpassword'
    })
    response = client.post('/api/usuarios/cadastro', json={
        'username': 'testuser',
        'password': 'otherpassword'
    })
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data

def test_login_e_tarefas(client):
    # Cadastrar usuário
    client.post('/api/usuarios/cadastro', json={
        'username': 'taskuser',
        'password': 'mypassword'
    })

    # Fazer login
    login_res = client.post('/api/usuarios/login', json={
        'username': 'taskuser',
        'password': 'mypassword'
    })
    assert login_res.status_code == 200
    token = login_res.get_json()['token']
    assert token is not None

    headers = {
        'Authorization': f'Bearer {token}'
    }

    # Criar tarefa
    create_res = client.post('/api/tarefas/create', json={
        'titulo': 'Estudar Flask',
        'descricao': 'Completar testes unitários'
    }, headers=headers)
    assert create_res.status_code == 201
    tarefa_id = create_res.get_json()['id']

    # Listar tarefas
    list_res = client.get('/api/tarefas/', headers=headers)
    assert list_res.status_code == 200
    tarefas = list_res.get_json()
    assert len(tarefas) == 1
    assert tarefas[0]['titulo'] == 'Estudar Flask'

    # Atualizar tarefa
    update_res = client.put(f'/api/tarefas/{tarefa_id}', json={
        'titulo': 'Estudar Flask Avançado',
        'concluida': True
    }, headers=headers)
    assert update_res.status_code == 200

    # Deletar tarefa
    delete_res = client.delete(f'/api/tarefas/{tarefa_id}', headers=headers)
    assert delete_res.status_code == 200

    # Verificar que lista está vazia
    list_res_after = client.get('/api/tarefas/', headers=headers)
    assert len(list_res_after.get_json()) == 0
