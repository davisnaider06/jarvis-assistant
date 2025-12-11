import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("ERRO: Chave de API não encontrada! Verifique o arquivo .env")
    exit()

genai.configure(api_key=API_KEY)

print ("🔍 Buscando modelos disponíveis para sua chave...")

try: 
    for m in genai.list_models():
        if'generatorContent' in m.supported_generation_methods:
            print(f"✅ Disponível: {m.name}")
except Exception as e:
    print(f"Erro ao listar: {e}")