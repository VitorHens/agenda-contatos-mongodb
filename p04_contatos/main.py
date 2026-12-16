"""Projeto 04: agenda com filtro por nome e indice unico."""
import re
from pymongo.errors import DuplicateKeyError
from email_validator import validate_email, EmailNotValidError
from conexao import banco


def validar_email(email):
    try:
        return validate_email(email, check_deliverability=False).normalized.lower()
    except EmailNotValidError:
        print('E-mail inválido. Exemplo: nome@dominio.com')
        return None


contatos = banco['contatos_p04']
contatos.create_index('email', unique=True)

while True:
    print('\n[1] Adicionar [2] Buscar [3] Atualizar [4] Remover [0] Sair')
    op = input('Opção: ').strip()
    if op == '1':
        nome = input('Nome: ').strip()
        email = validar_email(input('E-mail: ').strip())
        if email is None: continue
        telefone = input('Telefone: ').strip()
        empresa = input('Empresa (opcional): ').strip()
        if not nome or not telefone:
            print('Preencha o nome e o telefone.')
            continue
        try:
            contatos.insert_one({'nome': nome, 'email': email,
                                 'telefone': telefone, 'empresa': empresa})
            print('Contato salvo!')
        except DuplicateKeyError:
            print('E-mail já utilizado.')
    elif op == '2':
        trecho = input('Parte do nome: ').strip()
        if not trecho:
            print('Informe um termo.'); continue
        busca = {'nome': {'$regex': re.escape(trecho), '$options': 'i'}}
        encontrados = list(contatos.find(busca, {'_id': 0}).sort('nome'))
        if not encontrados:
            print('Nenhum encontrado.')
        else:
            for item in encontrados:
                print(item)
    elif op == '3':
        email = validar_email(input('E-mail do contato: ').strip())
        if email is None: continue
        telefone = input('Novo telefone: ').strip()
        if not telefone:
            print('Informe o novo telefone.')
            continue
        r = contatos.update_one({'email': email}, {'$set': {'telefone': telefone}})
        if not r.matched_count:
            print('Contato não encontrado.')
        elif not r.modified_count:
            print('Telefone já cadastrado neste contato.')
        else:
            print('Atualizado!')
    elif op == '4':
        email = validar_email(input('E-mail: ').strip())
        if email is None: continue
        contato = contatos.find_one({'email': email}, {'nome': 1})
        if not contato:
            print('Contato não encontrado.')
            continue
        if input(f"Excluir {contato['nome']} ({email})? [s/N] ").strip().lower() != 's':
            print('Exclusão cancelada.')
            continue
        r = contatos.delete_one({'_id': contato['_id'], 'email': email})
        print('Excluído!' if r.deleted_count else 'Contato não encontrado.')
    elif op == '0':
        break
    else:
        print('Opção inválida.')
