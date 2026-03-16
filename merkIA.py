import threading
import urllib.request
import urllib.error
import json
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox

GROQ_API_KEY = ""
GROQ_URL = ""
MODELO = "llama-3.3-70b-versatile"

def enviar_pregunta():
    pregunta = input_pregunta.get("1.0", "end").strip()
    if not pregunta:
        messagebox.showwarning("Aviso", "Escribe una pregunta primero.")
        return
    btn_enviar.config(state="disabled", text="Enviando...")
    threading.Thread(target=llamar_api, args=(pregunta,), daemon=True).start()

def llamar_api(pregunta):
    try:
        payload = json.dumps({
            "model": MODELO,
            "messages": [{"role": "user", "content": pregunta}]
        }).encode("utf-8")

        req = urllib.request.Request(
            GROQ_URL,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "application/json"
            }
        )

        with urllib.request.urlopen(req, timeout=30) as res:
            data = json.loads(res.read().decode("utf-8"))
            respuesta = data["choices"][0]["message"]["content"].strip()

        root.after(0, agregar_respuesta, pregunta, respuesta)

    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print("HTTP ERROR:", e.code, error_body)
        root.after(0, mostrar_error, f"HTTP {e.code}: {error_body}")
    except urllib.error.URLError as e:
        print("URL ERROR:", e.reason)
        root.after(0, mostrar_error, f"Error de conexion: {e.reason}")
    except Exception as e:
        print("EXCEPCION:", type(e).__name__, str(e))
        root.after(0, mostrar_error, f"{type(e).__name__}: {str(e)}")

def agregar_respuesta(pregunta, respuesta):
    label = f"P: {pregunta[:55]}{'...' if len(pregunta) > 55 else ''}"
    historial.append({"label": label, "respuesta": respuesta})
    valores = [item["label"] for item in historial]
    combo_respuestas["values"] = valores
    combo_respuestas.current(len(valores) - 1)
    mostrar_respuesta_seleccionada(None)
    btn_enviar.config(state="normal", text="  Enviar  ")

def mostrar_respuesta_seleccionada(event):
    idx = combo_respuestas.current()
    if idx >= 0:
        texto_respuesta.config(state="normal")
        texto_respuesta.delete("1.0", "end")
        texto_respuesta.insert("end", historial[idx]["respuesta"])
        texto_respuesta.config(state="disabled")

def mostrar_error(error):
    print(f"ERROR: {error}")
    messagebox.showerror("Error", f"No se pudo obtener respuesta:\n{error}")
    btn_enviar.config(state="normal", text="  Enviar  ")

# --- UI ---
root = ttk.Window(themename="superhero")
root.title("Chat con IA - Groq Llama 3")
root.geometry("660x580")
root.resizable(False, False)

historial = []

# Titulo
ttk.Label(root, text="Chat con Inteligencia Artificial",
          font=("Helvetica", 14, "bold"), bootstyle="info").pack(pady=(18, 4))

ttk.Separator(root).pack(fill="x", padx=20, pady=(0, 10))

# Input pregunta
ttk.Label(root, text="Escribe tu pregunta:", font=("Helvetica", 10)).pack(anchor="w", padx=25)

frame_input = ttk.Frame(root)
frame_input.pack(padx=25, fill="x")

input_pregunta = ttk.Text(frame_input, height=4, font=("Helvetica", 10), wrap="word")
input_pregunta.pack(fill="x")

# Boton enviar
btn_enviar = ttk.Button(root, text="  Enviar  ", bootstyle="info",
                        command=enviar_pregunta, width=14)
btn_enviar.pack(pady=12)

ttk.Separator(root).pack(fill="x", padx=20, pady=(0, 10))

# Historial
ttk.Label(root, text="Historial de preguntas:", font=("Helvetica", 10)).pack(anchor="w", padx=25)

combo_respuestas = ttk.Combobox(root, state="readonly", font=("Helvetica", 10), width=72)
combo_respuestas.pack(padx=25, pady=(4, 10), fill="x")
combo_respuestas.bind("<<ComboboxSelected>>", mostrar_respuesta_seleccionada)

# Area de respuesta
ttk.Label(root, text="Respuesta:", font=("Helvetica", 10)).pack(anchor="w", padx=25)

frame_resp = ttk.Frame(root, bootstyle="secondary")
frame_resp.pack(padx=25, pady=(4, 20), fill="both", expand=True)

texto_respuesta = ttk.Text(frame_resp, font=("Helvetica", 10), wrap="word",
                           state="disabled", height=10)
scroll = ttk.Scrollbar(frame_resp, orient="vertical", command=texto_respuesta.yview)
texto_respuesta.configure(yscrollcommand=scroll.set)
scroll.pack(side="right", fill="y")
texto_respuesta.pack(side="left", fill="both", expand=True)

root.mainloop()
