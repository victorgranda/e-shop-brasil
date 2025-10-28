import streamlit as st
from pymongo import MongoClient
import pandas as pd
from faker import Faker
import random


client = MongoClient("mongodb://admin:senha123@127.0.0.1:27017/")
db = client['e_shop']
clientes_col = db['clientes']
produtos_col = db['produtos']
pedidos_col = db['pedidos']

st.title("E-Shop Brasil - Gestão de Dados")


fake = Faker()

def gerar_cliente():
    return {
        "nome": fake.name(),
        "email": fake.email(),
        "telefone": fake.phone_number(),
        "endereco": fake.address()
    }

def gerar_produto():
    return {
        "nome": fake.word().capitalize(),
        "categoria": random.choice(["Eletrônicos", "Moda", "Casa", "Esporte"]),
        "preco": round(random.uniform(10, 500), 2),
        "estoque": random.randint(1, 100)
    }

def gerar_pedido():
    cliente = random.choice(list(clientes_col.find({}, {"_id":0})))
    produto = random.choice(list(produtos_col.find({}, {"_id":0})))
    return {
        "cliente": cliente["nome"],
        "produto": produto["nome"],
        "quantidade": random.randint(1,5),
        "total": round(produto["preco"] * random.randint(1,5), 2)
    }


menu = ["Visualizar Dados", "Inserir Dados", "Editar Dados", "Excluir Dados", "Gerar Dados Falsos"]
choice = st.sidebar.selectbox("Menu", menu)


if choice == "Visualizar Dados":
    st.subheader("Clientes")
    st.dataframe(pd.DataFrame(list(clientes_col.find({}, {"_id":0}))))

    st.subheader("Produtos")
    st.dataframe(pd.DataFrame(list(produtos_col.find({}, {"_id":0}))))

    st.subheader("Pedidos")
    st.dataframe(pd.DataFrame(list(pedidos_col.find({}, {"_id":0}))))


elif choice == "Inserir Dados":
    st.subheader("Inserir Cliente")
    nome = st.text_input("Nome")
    email = st.text_input("Email")
    telefone = st.text_input("Telefone")
    endereco = st.text_area("Endereço")
    if st.button("Adicionar Cliente"):
        clientes_col.insert_one({"nome":nome, "email":email, "telefone":telefone, "endereco":endereco})
        st.success("Cliente adicionado!")

    st.subheader("Inserir Produto")
    nome_prod = st.text_input("Nome do Produto", key="nome_prod")
    categoria = st.selectbox("Categoria", ["Eletrônicos", "Moda", "Casa", "Esporte"])
    preco = st.number_input("Preço", min_value=0.0)
    estoque = st.number_input("Estoque", min_value=0)
    if st.button("Adicionar Produto"):
        produtos_col.insert_one({"nome":nome_prod, "categoria":categoria, "preco":preco, "estoque":estoque})
        st.success("Produto adicionado!")

elif choice == "Editar Dados":
    st.subheader("Editar Cliente")
    clientes = list(clientes_col.find({}, {"_id":0}))
    if clientes:
        cliente_selecionado = st.selectbox("Selecione Cliente", [c["nome"] for c in clientes])
        cliente = clientes_col.find_one({"nome": cliente_selecionado})
        novo_nome = st.text_input("Nome", cliente["nome"])
        novo_email = st.text_input("Email", cliente["email"])
        novo_telefone = st.text_input("Telefone", cliente["telefone"])
        novo_endereco = st.text_area("Endereço", cliente["endereco"])
        if st.button("Salvar Alterações"):
            clientes_col.update_one({"nome": cliente_selecionado}, {"$set":{
                "nome":novo_nome, "email":novo_email, "telefone":novo_telefone, "endereco":novo_endereco
            }})
            st.success("Cliente atualizado!")


elif choice == "Excluir Dados":
    st.subheader("Excluir Cliente")
    clientes = list(clientes_col.find({}, {"_id":0}))
    if clientes:
        cliente_selecionado = st.selectbox("Selecione Cliente para excluir", [c["nome"] for c in clientes])
        if st.button("Excluir Cliente"):
            clientes_col.delete_one({"nome":cliente_selecionado})
            st.success("Cliente excluído!")


elif choice == "Gerar Dados Falsos":
    st.subheader("Gerar Dados Falsos")
    qtd_clientes = st.number_input("Quantidade de clientes", min_value=1, value=5)
    qtd_produtos = st.number_input("Quantidade de produtos", min_value=1, value=5)
    qtd_pedidos = st.number_input("Quantidade de pedidos", min_value=1, value=5)
    
    if st.button("Gerar Clientes"):
        for _ in range(qtd_clientes):
            clientes_col.insert_one(gerar_cliente())
        st.success(f"{qtd_clientes} clientes gerados!")
    
    if st.button("Gerar Produtos"):
        for _ in range(qtd_produtos):
            produtos_col.insert_one(gerar_produto())
        st.success(f"{qtd_produtos} produtos gerados!")
    
    if st.button("Gerar Pedidos"):
        for _ in range(qtd_pedidos):
            pedidos_col.insert_one(gerar_pedido())
        st.success(f"{qtd_pedidos} pedidos gerados!")