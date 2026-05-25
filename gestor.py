"""
========================================
Sistema Profesional de Gestión de Tareas
========================================

Características:
- Persistencia en JSON
- Uso de clases y dataclasses
- Manejo de errores
- Validaciones
- Fechas automáticas
- Prioridades
- Búsqueda de tareas
- Estadísticas
- Tipado estático
- Código escalable y mantenible
"""

from __future__ import annotations

from dotenv import load_dotenv

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Optional
from enum import Enum

import json
import os


# =========================================================
# CONFIGURACIÓN
# =========================================================

load_dotenv()

PROYECTO = os.getenv("PROYECTO", "Task Manager")
VERSION = os.getenv("VERSION", "2.0")
ARCHIVO_DATOS = os.getenv("ARCHIVO_DATOS", "tareas.json")


# =========================================================
# ENUMS
# =========================================================

class Prioridad(Enum):
    BAJA = "Baja"
    MEDIA = "Media"
    ALTA = "Alta"


# =========================================================
# MODELO
# =========================================================

@dataclass
class Tarea:
    id: int
    descripcion: str
    prioridad: str
    completada: bool = False
    fecha_creacion: str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    fecha_completada: Optional[str] = None


# =========================================================
# GESTOR PRINCIPAL
# =========================================================

class GestorTareas:

    def __init__(self, archivo: str):
        self.archivo = archivo
        self.tareas: List[Tarea] = []
        self._cargar_datos()

    # =====================================================
    # PERSISTENCIA
    # =====================================================

    def _guardar_datos(self) -> None:
        """
        Guarda las tareas en un archivo JSON.
        """

        with open(self.archivo, "w", encoding="utf-8") as f:
            json.dump(
                [asdict(t) for t in self.tareas],
                f,
                indent=4,
                ensure_ascii=False
            )

    def _cargar_datos(self) -> None:
        """
        Carga las tareas desde el archivo JSON.
        """

        if not os.path.exists(self.archivo):
            return

        try:
            with open(self.archivo, "r", encoding="utf-8") as f:
                datos = json.load(f)

                self.tareas = [
                    Tarea(**tarea)
                    for tarea in datos
                ]

        except json.JSONDecodeError:
            print("⚠ Archivo JSON corrupto. Se iniciará vacío.")
            self.tareas = []

    # =====================================================
    # UTILIDADES
    # =====================================================

    def _generar_id(self) -> int:
        """
        Genera IDs automáticos incrementales.
        """

        if not self.tareas:
            return 1

        return max(t.id for t in self.tareas) + 1

    def _buscar_tarea(self, id_tarea: int) -> Tarea:
        """
        Busca una tarea por ID.
        """

        for tarea in self.tareas:
            if tarea.id == id_tarea:
                return tarea

        raise ValueError(f"No existe una tarea con ID {id_tarea}")

    # =====================================================
    # CRUD
    # =====================================================

    def agregar_tarea(
        self,
        descripcion: str,
        prioridad: Prioridad = Prioridad.MEDIA
    ) -> Tarea:
        """
        Agrega una nueva tarea.
        """

        descripcion = descripcion.strip()

        if not descripcion:
            raise ValueError("La descripción no puede estar vacía")

        tarea = Tarea(
            id=self._generar_id(),
            descripcion=descripcion,
            prioridad=prioridad.value
        )

        self.tareas.append(tarea)
        self._guardar_datos()

        return tarea

    def listar_tareas(self) -> List[Tarea]:
        """
        Retorna todas las tareas.
        """

        return sorted(
            self.tareas,
            key=lambda t: (
                t.completada,
                t.prioridad
            )
        )

    def completar_tarea(self, id_tarea: int) -> Tarea:
        """
        Marca una tarea como completada.
        """

        tarea = self._buscar_tarea(id_tarea)

        if tarea.completada:
            raise ValueError("La tarea ya estaba completada")

        tarea.completada = True
        tarea.fecha_completada = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        self._guardar_datos()

        return tarea

    def eliminar_tarea(self, id_tarea: int) -> None:
        """
        Elimina una tarea.
        """

        tarea = self._buscar_tarea(id_tarea)

        self.tareas.remove(tarea)

        self._guardar_datos()

    def editar_tarea(
        self,
        id_tarea: int,
        nueva_descripcion: str
    ) -> Tarea:
        """
        Edita la descripción de una tarea.
        """

        nueva_descripcion = nueva_descripcion.strip()

        if not nueva_descripcion:
            raise ValueError("La descripción no puede estar vacía")

        tarea = self._buscar_tarea(id_tarea)

        tarea.descripcion = nueva_descripcion

        self._guardar_datos()

        return tarea

    # =====================================================
    # BÚSQUEDA Y FILTROS
    # =====================================================

    def buscar_por_texto(self, texto: str) -> List[Tarea]:
        """
        Busca tareas por coincidencia parcial.
        """

        texto = texto.lower()

        return [
            tarea
            for tarea in self.tareas
            if texto in tarea.descripcion.lower()
        ]

    def tareas_completadas(self) -> List[Tarea]:
        return [t for t in self.tareas if t.completada]

    def tareas_pendientes(self) -> List[Tarea]:
        return [t for t in self.tareas if not t.completada]

    # =====================================================
    # ESTADÍSTICAS
    # =====================================================

    def estadisticas(self) -> dict:

        total = len(self.tareas)
        completadas = len(self.tareas_completadas())
        pendientes = len(self.tareas_pendientes())

        porcentaje = (
            (completadas / total) * 100
            if total > 0 else 0
        )

        return {
            "total": total,
            "completadas": completadas,
            "pendientes": pendientes,
            "progreso": f"{porcentaje:.2f}%"
        }

    # =====================================================
    # INTERFAZ
    # =====================================================

    def mostrar_tareas(self, tareas: Optional[List[Tarea]] = None):

        tareas = tareas or self.tareas

        if not tareas:
            print("\nNo hay tareas registradas.\n")
            return

        print("\n========== LISTA DE TAREAS ==========\n")

        for tarea in tareas:

            estado = "✓" if tarea.completada else "○"

            print(
                f"""
ID: {tarea.id}
Estado: {estado}
Descripción: {tarea.descripcion}
Prioridad: {tarea.prioridad}
Creada: {tarea.fecha_creacion}
Completada: {tarea.fecha_completada or "Pendiente"}
----------------------------------------
"""
            )


# =========================================================
# DEMO
# =========================================================

if __name__ == "__main__":

    print(f"\n{PROYECTO} v{VERSION}\n")

    gestor = GestorTareas(ARCHIVO_DATOS)

    try:

        # Crear tareas
        gestor.agregar_tarea(
            "Configurar entorno Python",
            Prioridad.ALTA
        )

        gestor.agregar_tarea(
            "Crear repositorio GitHub",
            Prioridad.MEDIA
        )

        gestor.agregar_tarea(
            "Implementar autenticación",
            Prioridad.ALTA
        )

        gestor.agregar_tarea(
            "Escribir documentación",
            Prioridad.BAJA
        )

        # Completar tarea
        gestor.completar_tarea(1)

        # Mostrar tareas
        gestor.mostrar_tareas()

        # Buscar
        print("\n========== BÚSQUEDA ==========")

        resultados = gestor.buscar_por_texto("github")

        gestor.mostrar_tareas(resultados)

        # Estadísticas
        print("\n========== ESTADÍSTICAS ==========\n")

        stats = gestor.estadisticas()

        for clave, valor in stats.items():
            print(f"{clave.capitalize()}: {valor}")

    except ValueError as error:
        print(f"\n❌ Error: {error}\n")

    except Exception as error:
        print(f"\n⚠ Error inesperado: {error}\n")