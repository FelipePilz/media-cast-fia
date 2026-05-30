# -*- coding: utf-8 -*-
import streamlit as st
import os
import tempfile
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from gtts import gTTS

API_KEY = "API_KEY AQUI"
os.environ['GROQ_API_KEY'] = API_KEY

chat = ChatGroq(model='llama-3.3-70b-versatile', temperature=0.7)

st.set_page_config(page_title="MediaCast - Automação de Conteúdo", page_icon="🎙️", layout="wide")

st.title("🎙️ MediaCast — Geração Automatizada de Roteiro e Áudio")
st.subheader("Solução inteligente para aceleração de produção de conteúdo e redução de custos")

col1, col2 = st.columns([1, 2])

with col1:
    st.header("1. Contexto e RAG")

    uploaded_file = st.file_uploader("Envie um documento de referência (.txt) para enriquecer o contexto do roteiro (RAG):", type=["txt"])

    contexto_documento = ""
    if uploaded_file is not None:
        contexto_documento = uploaded_file.read().decode("utf-8")
        st.success("Documento acoplado com sucesso ao contexto da IA!")
        with st.expander("Ver conteúdo do documento"):
            st.text(contexto_documento)

    tipo_conteudo = st.selectbox("Tipo de Conteúdo:", ["Podcast", "Vídeo para YouTube", "Reels / TikTok", "Audiolivro"])
    tom_voz = st.selectbox("Tom de Voz:", ["Profissional e Técnico", "Informal e Descontraído", "Dinâmico e Motivacional", "Didático"])
    publico_alvo = st.text_input("Público-alvo:", placeholder="Ex: Estudantes de TI, Clientes de Impressão 3D...")

    instrucao_usuario = st.text_area("Sobre o que será o roteiro? (Instruções ou tema central):",
                                     placeholder="Ex: Crie um episódio explicando as vantagens do filamento PETG na impressão 3D frente ao PLA.")

    botao_gerar = st.button("🚀 Gerar Roteiro e Áudio")

with col2:
    st.header("2. Conteúdo Gerado")

    if "roteiro_gerado" not in st.session_state:
        st.session_state.roteiro_gerado = ""
    if "audio_path" not in st.session_state:
        st.session_state.audio_path = None

    if botao_gerar:
        if not instrucao_usuario:
            st.error("Por favor, insira o tema central ou instruções para o roteiro.")
        else:
            with st.spinner("Transformando texto e gerando roteiro adaptado..."):
                system_prompt = f"""Você é o roteirista especialista do MediaCast.
                Sua tarefa é criar um roteiro fluido e natural pronto para ser locutado (transformado em áudio).

                Especificações do Roteiro:
                - Formato: {tipo_conteudo}
                - Tom de voz: {tom_voz}
                - Público-Alvo: {publico_alvo}

                Base de Conhecimento Adicional (RAG):
                {contexto_documento if contexto_documento else "Nenhum documento de referência extra enviado."}

                Regra crucial: Escreva APENAS as falas que devem ser ditas pelo locutor. Não inclua marcações como '[Música de fundo]', '[Corta para]', ou nomes de personagens como 'Locutor:', pois este texto será lido por um sintetizador de voz direto.
                """

                template = ChatPromptTemplate.from_messages([
                    ('system', system_prompt),
                    ('user', f"Crie o roteiro com base nisso: {instrucao_usuario}")
                ])

                chain = template | chat
                resultado_texto = chain.invoke({}).content
                st.session_state.roteiro_gerado = resultado_texto

            with st.spinner("Sintetizando áudio a partir do roteiro gerado..."):
                try:
                    tts = gTTS(text=st.session_state.roteiro_gerado, lang='pt', tld='com.br')

                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
                    tts.save(temp_file.name)
                    st.session_state.audio_path = temp_file.name
                except Exception as e:
                    st.error(f"Erro ao gerar o áudio: {e}")

    if st.session_state.roteiro_gerado:
        st.subheader("📄 Roteiro Final para Locução")
        st.text_area("Texto transcrito/transformado:", value=st.session_state.roteiro_gerado, height=300)

    if st.session_state.audio_path and os.path.exists(st.session_state.audio_path):
        st.subheader("🔊 Player de Áudio")
        with open(st.session_state.audio_path, "rb") as audio_file:
            st.audio(audio_file.read(), format="audio/mp3")

        with open(st.session_state.audio_path, "rb") as audio_file:
            st.download_button(
                label="⬇️ Baixar Áudio (.mp3)",
                data=audio_file,
                file_name="mediacast_output.mp3",
                mime="audio/mp3"
            )