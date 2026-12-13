# -*- coding: utf-8 -*-
"""Extrae IL de la ruta DB del ejecutable PRO EVO Editing Studio 2010.

Colocar este archivo junto a clr.py e il.py del repositorio.
No modifica el EXE ni ningún archivo del juego.
Requiere Python 3 en Windows (tkinter incluido).
"""
from __future__ import print_function

import os
import tkinter as tk
from tkinter import filedialog, messagebox

from clr import CLR
from il import disasm


TARGETS = (
    "Read_data_players_DB",
    "Read_data_players_OF",
    "LireDataPlayer",
    "ChargerOF2",
    "Save_Players_DB",
    "Save_Players_OF",
    "Save_Players_04",
)


def main():
    root = tk.Tk()
    root.withdraw()

    exe_path = filedialog.askopenfilename(
        title="Seleccionar PRO EVO Editing Studio 2010.exe",
        filetypes=[("Ejecutable .NET", "*.exe"), ("Todos los archivos", "*.*")]
    )
    if not exe_path:
        return

    try:
        image = CLR(exe_path)
        methods = []
        for namespace, type_name, type_methods, fields in image.types():
            full_type = (namespace + "." + type_name).strip(".")
            for method in type_methods:
                # CLR.types(): (nombre, RVA, ImplFlags, Flags)
                name, rva, impl_flags, flags = method
                methods.append({
                    "type": full_type,
                    "name": name,
                    "rva": rva,
                    "impl_flags": impl_flags,
                    "flags": flags,
                })

        decoded = []
        errors = []
        for item in methods:
            if not item["rva"]:
                continue
            try:
                body = disasm(image, item["rva"])
                text = "\n".join(body)
                decoded.append((item, text))
            except Exception as exc:
                errors.append("{}::{} RVA=0x{:08X}: {}".format(
                    item["type"], item["name"], item["rva"], exc
                ))

        # Métodos objetivo y cualquier método cuyo IL invoque uno de ellos.
        selected = []
        for item, body in decoded:
            is_target = item["name"] in TARGETS
            is_caller = any(target in body for target in TARGETS)
            is_db_related = (
                item["type"].endswith(".Editeur")
                and any(token in item["name"].lower()
                        for token in ("db", "database", "open", "save"))
            )
            if is_target or is_caller or is_db_related:
                selected.append((item, body, is_target, is_caller, is_db_related))

        lines = []
        lines.append("PRO EVO Editing Studio 2010 - auditoría IL de ruta DB")
        lines.append("Ejecutable: " + os.path.abspath(exe_path))
        lines.append("Tipos/métodos enumerados: {}".format(len(methods)))
        lines.append("Métodos con IL decodificado: {}".format(len(decoded)))
        lines.append("Métodos seleccionados: {}".format(len(selected)))
        lines.append("")
        lines.append("=== ÍNDICE DE MÉTODOS DB / OPEN / SAVE EN Editeur ===")
        for item in methods:
            if item["type"].endswith(".Editeur") and any(
                token in item["name"].lower()
                for token in ("db", "database", "open", "save", "charger", "read_data")
            ):
                lines.append("{} RVA=0x{:08X}".format(item["name"], item["rva"]))

        lines.append("")
        lines.append("=== CUERPOS IL SELECCIONADOS ===")
        for item, body, is_target, is_caller, is_db_related in selected:
            tags = []
            if is_target:
                tags.append("OBJETIVO")
            if is_caller:
                tags.append("LLAMA A MÉTODO OBJETIVO")
            if is_db_related:
                tags.append("NOMBRE DB/OPEN/SAVE")
            lines.append("")
            lines.append("--- {}::{} RVA=0x{:08X} [{}] ---".format(
                item["type"], item["name"], item["rva"], ", ".join(tags)
            ))
            lines.append(body)

        lines.append("")
        lines.append("=== ERRORES DE DECODIFICACIÓN ===")
        lines.extend(errors if errors else ["Ninguno."])

        output_path = filedialog.asksaveasfilename(
            title="Guardar auditoría IL",
            initialfile="PRO_EVO_DB_ROUTE_IL.txt",
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        if not output_path:
            return

        with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write("\n".join(lines))

        messagebox.showinfo(
            "Extracción terminada",
            "Se guardó la auditoría IL.\n\n"
            "Métodos enumerados: {}\n"
            "Métodos seleccionados: {}\n"
            "Errores de decodificación: {}\n\n"
            "No se modificó el ejecutable.".format(
                len(methods), len(selected), len(errors)
            )
        )
    except Exception as exc:
        messagebox.showerror("Error al extraer IL", str(exc))


if __name__ == "__main__":
    main()
