from dotenv import load_dotenv
import os
from dataclasses import dataclass, asdict
from typing import List

# ==============================
# Configuración del proyecto
# ==============================

load_dotenv()

PROYECTO = os.getenv("PROYECTO", "Sin nombre")
VERSION = os.getenv("VERSION", "1.0")

# ==============================
# Modelo de datos
# ==============================

@dataclass
class Tarea:
    id: int
    descripcion: str
    completada: bool = False


# ==============================
# Gestor de tareas
# ==============================

class GestorTareas:
    def __init__(self):
        self.tareas: List[Tarea] = []
        self.contador_id = 1

    def agregar_tarea(self, descripcion: str) -> Tarea:
        """
        Agrega una nueva tarea.
        """

        descripcion = descripcion.strip()

        if not descripcion:
            raise ValueError("La descripción no puede estar vacía")

        tarea = Tarea(
            id=self.contador_id,
            descripcion=descripcion
        )

        self.tareas.append(tarea)
        self.contador_id += 1

        return tarea

    def listar_tareas(self) -> List[Tarea]:
        """
        Retorna todas las tareas.
        """
        return self.tareas

    def completar_tarea(self, id_tarea: int) -> Tarea:
        """
        Marca una tarea como completada.
        """

        tarea = self.buscar_tarea(id_tarea)
        tarea.completada = True

        return tarea

    def eliminar_tarea(self, id_tarea: int) -> None:
        """
        Elimina una tarea por ID.
        """

        tarea = self.buscar_tarea(id_tarea)
        self.tareas.remove(tarea)

    def buscar_tarea(self, id_tarea: int) -> Tarea:
        """
        Busca una tarea por ID.
        """

        for tarea in self.tareas:
            if tarea.id == id_tarea:
                return tarea

        raise ValueError(f"Tarea con ID {id_tarea} no encontrada")

    def mostrar_tareas(self) -> None:
        """
        Imprime todas las tareas en consola.
        """

        if not self.tareas:
            print("No hay tareas registradas")
            return

        print("\nLista de tareas:\n")

        for tarea in self.tareas:
            estado = "✓" if tarea.completada else "○"
            print(f"{estado} [{tarea.id}] {tarea.descripcion}")

    def exportar_diccionarios(self):
        """
        Convierte las tareas a diccionarios.
        Útil para JSON o APIs.
        """
        return [asdict(t) for t in self.tareas]


# ==============================
# Programa principal
# ==============================

if __name__ == "__main__":

    print(f"\nProyecto: {PROYECTO} v{VERSION}\n")

    gestor = GestorTareas()

    try:
        gestor.agregar_tarea("Configurar entorno de desarrollo")
        gestor.agregar_tarea("Crear repositorio en GitHub")
        gestor.agregar_tarea("Hacer primer commit")

        gestor.completar_tarea(1)

        gestor.mostrar_tareas()

    except ValueError as error:
        print(f"Error: {error}") 