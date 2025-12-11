import google.generativeai as genai
import edge_tts
import pygame
import asyncio
import speech_recoginition as sr
import max_output_tokens
from dontenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("ERRO: Chave de API não encontrada! Verifique o arquivo .env")
    exit()


genai.configure(api_key=API_KEY)

generation_config = {
    "temperature": 0.7, # 0 = muito sério, 1 = muito criativo
    "top_p": 0.95,
    "top_k": 64,
    "max_output_tokens": 8192,
}

model = genai.GenerativeModel (
    model_name = "models/gemini-2.5-flash",
    generation_config = generation_config,
    system_instruction = "Você é o J.A.R.V.I.S., uma inteligência artificial criada para auxiliar seu criador. Você deve ser sucinto, técnico e ligeiramente sarcástico, como no filme do homem de ferro. Responda em português. e quando eu pedir apenas, responda em inglês"
)


async def falar(texto):
    VOZ = "pt-BR-AntonioNeural" # Voz masculina BR
    ARQUIVO_AUDIO = "fala_jarvis.mp3"
    
    # Gera o áudio
    try:
        comunicatte = edge_tts.Communicate(texto, VOZ)
        await comunicatte.save(ARQUIVO_AUDIO)

        pygame.mixer.init()
        pygame.mixer.music.load(ARQUIVO_AUDIO)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
            
        pygame.mixer.quit()

        try:
            os.remove(ARQUIVO_AUDIO)
        except PermissionError:
            pass

    except Exception as e:
        print(f"Erro ao tentar falar: {e}")


def ouvir_microfone():
    rec=sr.Recognizer()

    with sr.Microphone() as source:
        rec.adjust_fir_ambient_noise(sourc, duration=0.5)
        print("\n Ouvindo...")

        try:
            audio = rec.listen(sourcce, timeout=5, phrase_time_limit=10)
            print("Processando")

            texto = rec.recognize_google(audio, language = "pt-BR")
            print(texto)
            return texto

        except sr.WaitTimeOutError:
            return None #nn falou nada
        except sr.UnknownValueError:
            print("Não entendi")
            return None
        except sr.RequestError as e:
            print("Erro na requisição de áudio")
            return None

async def main():
    chat = model.start_chat(history=[])
    
    msg_inicial = "Sistemas online. Senhor, em que posso ajudar?"
    print(f"🤖 J.A.R.V.I.S: {msg_inicial}")
    await falar(msg_inicial) # Jarvis fala assim que liga

    while True:
        texto_usuario = ouvir_microfone()

        if not texto_usuario:
            continue
        
        if any(cmd in texto_usuario.lower() for cmd in ["sair", "exit", "tchau"]):
            tchau = "Desligando sistemas. Até logo."
            print(f"🤖 J.A.R.V.I.S: {tchau}")
            await falar(tchau)
            break

        try:
            # Envia e aguarda resposta
            response = chat.send_message(texto_usuario)
            resposta_ia = response.text
            
            print(f"🤖 J.A.R.V.I.S: {resposta_ia}")
            print("-" * 50)
            
            await falar(resposta_ia)
            
        except Exception as e:
            print(f"Erro na comunicação com a API: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nPrograma encerrado pelo usuário.")