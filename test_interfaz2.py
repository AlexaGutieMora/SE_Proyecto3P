import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk 
import json
import os

class SistemaExperto:
    def __init__(self, root):
        self.root = root
        self.root.title("SISTEMA EXPERTO PARA SOSPECHA DE EMBARAZO")
        self.puntaje_total = 0
        self.indice_pregunta = 0
        self.datos = self.cargar_conocimiento()
        try:
            self.raw_img1 = Image.open("1.png")
            self.w1, self.h1 = self.raw_img1.size
            self.bg_img_1 = ImageTk.PhotoImage(self.raw_img1)
            
            self.raw_img2 = Image.open("11.png")
            self.w2, self.h2 = self.raw_img2.size
            self.bg_img_2 = ImageTk.PhotoImage(self.raw_img2)

            self.raw_img3 = Image.open("13.png")
            self.w3, self.h3 = self.raw_img3.size
            self.bg_img_3 = ImageTk.PhotoImage(self.raw_img3)

        except Exception as e:
            messagebox.showerror("Error de Imagen", f"Falta alguna imagen (1.png, 2.png, 13.png).\nError: {e}")
            self.root.destroy()
            return

        self.root.geometry(f"{self.w1}x{self.h1}")
        self.root.resizable(False, False)
        self.mostrar_portada()

    def cargar_conocimiento(self):
        try:
            with open('conocimiento.json', 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            messagebox.showerror("Error", "No se encontró 'conocimiento.json'")
            self.root.destroy()
            return {}

    def limpiar_ventana(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def mostrar_portada(self):
        self.limpiar_ventana()
        self.root.geometry(f"{self.w1}x{self.h1}")

        canvas = tk.Canvas(self.root, width=self.w1, height=self.h1, highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        canvas.create_image(0, 0, image=self.bg_img_1, anchor="nw")

        btn_comenzar = tk.Button(self.root, text="COMENZAR", 
                                 font=("Arial Rounded MT Bold", 20, "bold"), bg="#a43b37", fg="white",
                                 command=self.iniciar_cuestionario, cursor="hand2")
        btn_comenzar.place(relx=0.5, rely=0.73, anchor="center", width=200, height=60)

    def iniciar_cuestionario(self):
        self.limpiar_ventana()
        self.root.geometry(f"{self.w2}x{self.h2}")
        
        canvas = tk.Canvas(self.root, width=self.w2, height=self.h2, highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        canvas.create_image(0, 0, image=self.bg_img_2, anchor="nw")

        self.lbl_pregunta = tk.Label(self.root, text="", font=("Arial Rounded MT Bold", 40), 
                                     wraplength=int(self.w2 * 0.8), justify="center", 
                                     bg="#ffe7e7", bd=0, relief="solid")
        self.lbl_pregunta.place(relx=0.5, rely=0.25, anchor="center", relwidth=0.8, height=165)

        tk.Button(self.root, text="SÍ", font=("Arial Rounded MT Bold", 28, "bold"), bg="#ab3965", fg="white", 
                  cursor="hand2", command=lambda: self.procesar_respuesta("si")
                  ).place(relx=0.35, rely=0.52, anchor="center", width=200, height=60)

        tk.Button(self.root, text="NO", font=("Arial Rounded MT Bold", 28, "bold"), bg="#8b274e", fg="white", 
                  cursor="hand2", command=lambda: self.procesar_respuesta("no")
                  ).place(relx=0.65, rely=0.52, anchor="center", width=200, height=60)
        
        self.lbl_progreso = tk.Label(self.root, text="", bg="#ab3965", font=("Arial Rounded MT Bold", 12))
        self.lbl_progreso.place(relx=0.95, rely=0.95, anchor="se")

        self.mostrar_pregunta_actual()

    def mostrar_pregunta_actual(self):
        preguntas = self.datos['preguntas']
        if self.indice_pregunta < len(preguntas):
            pregunta_actual = preguntas[self.indice_pregunta]
            self.lbl_pregunta.config(text=pregunta_actual['texto'])
            self.lbl_progreso.config(text=f"P {self.indice_pregunta + 1}/{len(preguntas)}")
        else:
            self.finalizar_cuestionario()

    def procesar_respuesta(self, respuesta):
        pregunta_actual = self.datos['preguntas'][self.indice_pregunta]
        if respuesta == "si":
            self.puntaje_total += pregunta_actual['peso_si']
        self.indice_pregunta += 1
        self.mostrar_pregunta_actual()

    def finalizar_cuestionario(self):
        reglas = self.datos['inferencias']
        
        if self.puntaje_total >= reglas['rango_muy_probable']['min']:
            self.mostrar_resultados_en_pantalla("ALTA", rules=reglas['rango_muy_probable'], color="#b5090b")
        elif self.puntaje_total >= reglas['rango_probable']['min']:
            self.mostrar_resultados_en_pantalla("MEDIA", rules=reglas['rango_probable'], color="#FBC02D")
        else:
            self.mostrar_resultados_en_pantalla("BAJA", rules=reglas['rango_poco_probable'], color="#388E3C")

    def mostrar_resultados_en_pantalla(self, nivel, rules, color):
        self.limpiar_ventana()
        self.root.geometry(f"{self.w3}x{self.h3}")

        canvas = tk.Canvas(self.root, width=self.w3, height=self.h3, highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        canvas.create_image(0, 0, image=self.bg_img_3, anchor="nw")


        frame_resultados = tk.Frame(self.root, bg="#f6c9dc", bd=4, relief="ridge")
        frame_resultados.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.8, relheight=0.6)
        tk.Label(frame_resultados, text="DIAGNÓSTICO FINAL", 
                 font=("Arial Rounded MT Bold", 18, "bold"), bg="#f6c9dc", fg="black").pack(pady=(20, 10))
        tk.Label(frame_resultados, text=f"Probabilidad: {nivel}", 
                 font=("Arial Rounded MT Bold", 20, "bold"), bg="#f6c9dc", fg=color).pack(pady=5)
        tk.Label(frame_resultados, text=rules['mensaje'], 
                 font=("Arial Rounded MT Bold", 12), bg="#f6c9dc", wraplength=400, justify="center").pack(pady=10)
        caja_rec = tk.Label(frame_resultados, text=f"Recomendación:\n{rules['accion']}", 
                            font=("Arial Rounded MT Bold", 11, "italic"), bg="#a45172", fg="#000",
                            wraplength=380, justify="center", padx=10, pady=10, relief="sunken")
        caja_rec.pack(pady=10, padx=20, fill="x")
        btn_cerrar = tk.Button(self.root, text="CERRAR", 
                               font=("Arial Rounded MT Bold", 12, "bold"), bg="#555", fg="white", 
                               cursor="hand2", command=self.root.destroy)
        btn_cerrar.place(relx=0.5, rely=0.88, anchor="center", width=200, height=50)

if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaExperto(root)
    root.mainloop()