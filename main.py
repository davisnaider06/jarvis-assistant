import os
import json 
from groq import Groq
import edge_tts
import pygame
import asyncio
import speech_recognition as sr
import time
from dotenv import load_dotenv

# Importa nossas ferramentas configuradas
import ferramentas 

load_dotenv()

# Configuração da Chave
API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY:
    print("⚠️ AVISO: Chave da GROQ não encontrada no .env")

client = Groq(api_key=API_KEY)
pygame.mixer.init(frequency=24000, buffer=4096)

# Instrução System
SYSTEM_PROMPT = (
    "Você é o J.A.R.V.I.S. "
    "Você tem acesso a ferramentas para controlar o PC. "
    "Se o usuário pedir algo que exija uma ação (abrir site, ver hora, calculadora), "
    "USE AS FERRAMENTAS disponíveis. Não apenas diga que vai fazer, faça."
    "Responda de forma curta e objetiva."
)

async def falar(texto):
    VOZ = "pt-BR-FranciscaNeural"
    timestamp = int(time.time() * 1000)
    ARQUIVO = f"temp_groq_{timestamp}.mp3"
    
    texto_limpo = texto.replace("*", "").strip()
    if not texto_limpo: return

    try:
        comunicatte = edge_tts.Communicate(texto_limpo, VOZ, rate="+10%")
        await comunicatte.save(ARQUIVO)
        
        pygame.mixer.music.load(ARQUIVO)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
        
        pygame.mixer.music.unload()
        try: os.remove(ARQUIVO)
        except: pass
        
    except Exception as e:
        print(f"Erro TTS: {e}")

def ouvir_microfone():
    rec = sr.Recognizer()
    with sr.Microphone() as source:
        rec.adjust_for_ambient_noise(source, duration=0.3)
        print("🎤")
        try:
            audio = rec.listen(source, timeout=5, phrase_time_limit=10)
            texto = rec.recognize_google(audio, language="pt-BR")
            print(f"🗣️: {texto}")
            return texto
        except:
            return None


def processar_ia(texto_usuario, historico_chat):
    historico_chat.append({"role": "user", "content": texto_usuario})
    
    try:
        resposta_inicial = client.chat.completions.create(
            messages=historico_chat,
            model="llama-3.3-70b-versatile",
            tools=ferramentas.ferramentas_schema, 
            tool_choice="auto",
            temperature=0.6,
        )
        
        mensagem_resposta = resposta_inicial.choices[0].message
        if mensagem_resposta.tool_calls:
            print("🔧 J.A.R.V.I.S decidiu usar uma ferramenta...")
            historico_chat.append(mensagem_resposta)
            # Loop para executar todas as ferramentas solicitadas
            for tool_call in mensagem_resposta.tool_calls:
                nome_funcao = tool_call.function.name
                argumentos = json.loads(tool_call.function.arguments)
                
                print(f"   --> Executando: {nome_funcao} com {argumentos}")
                
                # Busca a função no nosso dicionário e executa
                funcao_para_chamar = ferramentas.funcoes_disponiveis.get(nome_funcao)
                
                if funcao_para_chamar:
                    # Executa a função Python real
                    if argumentos:
                        resultado = funcao_para_chamar(**argumentos)
                    else:
                        resultado = funcao_para_chamar()
                else:
                    resultado = "Erro: Ferramenta não encontrada."

                # Devolve o resultado para a IA
                historico_chat.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": nome_funcao,
                    "content": str(resultado),
                })

            resposta_final = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=historico_chat
            )
            
            texto_final = resposta_final.choices[0].message.content
            historico_chat.append({"role": "assistant", "content": texto_final})
            return texto_final

        else:
            # Se não teve tool, só devolve o texto normal
            texto_final = mensagem_resposta.content
            historico_chat.append({"role": "assistant", "content": texto_final})
            return texto_final
    
    except Exception as e:
        print(f"Erro Groq: {e}")
        return "Desculpe, erro no processamento."

async def main():
    print("🤖 J.A.R.V.I.S: Sistema Groq + Tools Ativado.")
    await falar("Sistemas online. Comandos de ação habilitados.")

    historico_chat = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    while True:
        print("\n" + "="*30)
        entrada = input("Davi (Enter p/ falar): ").strip()

        if entrada == "":
            texto_usuario = ouvir_microfone()
            if not texto_usuario: continue
        else:
            texto_usuario = entrada

        if texto_usuario.lower() in ["sair", "tchau"]:
            await falar("Desligando.")
            break

        print("🤖 Processando...")
        resposta = processar_ia(texto_usuario, historico_chat)
        
        print(f"🤖: {resposta}")
        await falar(resposta)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass