import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("ERRO: Chave de API não encontrada! Verifique o arquivo .env")
    exit()
genai.configure(api_key=API_KEY)

print("🔍 Perguntando ao Google quais modelos você tem acesso...")

try:
    modelos = genai.list_models()
    encontrou = False
    for m in modelos:
        if 'generateContent' in m.supported_generation_methods:
            print(f"NOME CORRETO: {m.name}")
            encontrou = True
    
    if not encontrou:
        print(" Nenhum modelo de texto encontrado. Verifique se a API Generative Language está ativada no Google Cloud.")

except Exception as e:
    print(f"Erro fatal: {e}")