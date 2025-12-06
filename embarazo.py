import json
import os

class SistemaExpertoEmbarazo:
    def __init__(self, archivo_json):
        self.archivo_json = archivo_json
        self.datos = self.cargar_conocimiento()
        self.puntaje_total = 0
        self.respuestas_usuario = {}

    def cargar_conocimiento(self):
        try:
            with open(self.archivo_json, 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            print(f"Error: No se encontró el archivo {self.archivo_json}")
            exit()

    def limpiar_pantalla(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def obtener_respuesta(self, pregunta):
        print(f"\n{pregunta['texto']}")
        print("Opciones válidas: " + ", ".join([f"[{op}]" for op in pregunta['opciones']]))
        
        while True:
            respuesta = input("Su respuesta: ").lower().strip()
            if respuesta in pregunta['opciones']:
                return respuesta
            print(f"-> Por favor, responda únicamente con una de las opciones indicadas: {pregunta['opciones']}")

    def motor_inferencia(self):
        self.limpiar_pantalla()
        print("="*60)
        print(self.datos['configuracion']['titulo'].center(60))
        print("="*60)
        print(f"\nAVISO: {self.datos['configuracion']['advertencia']}\n")
        print("Responda el siguiente cuestionario médico:")

        for pregunta in self.datos['preguntas']:
            respuesta = self.obtener_respuesta(pregunta)
            self.respuestas_usuario[pregunta['id']] = respuesta
            
            if respuesta == "si":
                self.puntaje_total += pregunta['peso_si']
            elif respuesta == "a veces" or respuesta == "levemente":
                # Inferencia parcial: damos la mitad del peso por incertidumbre
                self.puntaje_total += (pregunta['peso_si'] / 2)

    def diagnosticar(self):
        reglas = self.datos['inferencias']
        
        print("\n" + "="*60)
        print("RESULTADO DEL ANÁLISIS".center(60))
        print("="*60)

        if self.puntaje_total >= reglas['rango_muy_probable']['min']:
            resultado = reglas['rango_muy_probable']
            nivel = "ALTA"
        elif self.puntaje_total >= reglas['rango_probable']['min']:
            resultado = reglas['rango_probable']
            nivel = "MEDIA"
        else:
            resultado = reglas['rango_poco_probable']
            nivel = "BAJA"

        print(f"\nProbabilidad estimada: {nivel}")
        print(f"Interpretación: {resultado['mensaje']}")
        print(f"\nRECOMENDACIÓN MÉDICA:\n> {resultado['accion']}")
        print("\n" + "-"*60)

if __name__ == "__main__":
    sistema = SistemaExpertoEmbarazo("conocimiento.json")
    sistema.motor_inferencia()
    sistema.diagnosticar()

    input("\nPresione ENTER para salir del programa...")