#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Winning Eleven 2010 PS3 - Master League Money Editor
Python 3.8+; standard library only (Tkinter).
Works on the extracted DATA.BIN, not on the outer PS3 save container.
Never overwrites the source file.
"""

import os
import struct
import zlib
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from decimal import Decimal, InvalidOperation

MONEY_OFFSET = 0x33C714
CRC_OFFSET = 0x08
SIZE_OFFSET = 0x04
MIN_SIZE = MONEY_OFFSET + 4
UINT32_MAX = 0xFFFFFFFF

CURRENCIES = {
    "JPY - Yen": {"multiplier": 1000, "symbol": "¥", "decimals": 0},
    "USD - Dólar": {"multiplier": 10, "symbol": "$", "decimals": 0},
    "EUR - Euro": {"multiplier": 10, "symbol": "€", "decimals": 0},
    "GBP - Libra": {"multiplier": 10, "symbol": "£", "decimals": 0},
}


def read_u32_be(data, offset):
    return struct.unpack_from(">I", data, offset)[0]


def write_u32_be(data, offset, value):
    struct.pack_into(">I", data, offset, value)


def calculate_crc32(data):
    """CRC32 IEEE of the complete file with its CRC field zeroed."""
    work = bytearray(data)
    work[CRC_OFFSET:CRC_OFFSET + 4] = b"\x00\x00\x00\x00"
    return zlib.crc32(work) & UINT32_MAX


def validate_data(data):
    if len(data) < MIN_SIZE:
        raise ValueError(
            f"El archivo es demasiado pequeño ({len(data):,} bytes). "
            "No parece ser el DATA.BIN esperado."
        )

    declared_size = read_u32_be(data, SIZE_OFFSET)
    expected_size = len(data) - 32
    if declared_size != expected_size:
        raise ValueError(
            "La longitud de cabecera no coincide: "
            f"cabecera={declared_size:,}; tamaño-32={expected_size:,}. "
            "Se cancela por seguridad."
        )

    stored_crc = read_u32_be(data, CRC_OFFSET)
    calculated_crc = calculate_crc32(data)
    if stored_crc != calculated_crc:
        raise ValueError(
            f"CRC32 incorrecto. Guardado: {stored_crc:08X}; "
            f"calculado: {calculated_crc:08X}. "
            "No se modificará este archivo."
        )

    return read_u32_be(data, MONEY_OFFSET), stored_crc


def format_amount(internal, multiplier):
    amount = Decimal(internal) * Decimal(multiplier)
    return f"{int(amount):,}".replace(",", ".")


class MoneyEditor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Winning Eleven 2010 PS3 - Money Editor")
        self.geometry("690x390")
        self.minsize(620, 350)
        self.source_path = None
        self.source_data = None
        self.internal_value = None

        self.currency_var = tk.StringVar(value="JPY - Yen")
        self.amount_var = tk.StringVar()
        self.file_var = tk.StringVar(value="Ningún archivo abierto")
        self.status_var = tk.StringVar(value="Abrí un DATA.BIN extraído del guardado.")

        self._build_ui()

    def _build_ui(self):
        root = ttk.Frame(self, padding=16)
        root.pack(fill="both", expand=True)

        ttk.Label(
            root, text="Winning Eleven 2010 PS3",
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w")
        ttk.Label(
            root, text="Editor de dinero de Master League · DATA.BIN",
        ).pack(anchor="w", pady=(0, 12))

        file_row = ttk.Frame(root)
        file_row.pack(fill="x")
        ttk.Button(file_row, text="Abrir DATA.BIN", command=self.open_file).pack(side="left")
        ttk.Label(
            file_row, textvariable=self.file_var, wraplength=480
        ).pack(side="left", padx=10)

        ttk.Separator(root).pack(fill="x", pady=12)

        form = ttk.Frame(root)
        form.pack(fill="x")
        ttk.Label(form, text="Moneda:").grid(row=0, column=0, sticky="w", pady=5)
        currency = ttk.Combobox(
            form, textvariable=self.currency_var,
            values=list(CURRENCIES.keys()), state="readonly", width=22
        )
        currency.grid(row=0, column=1, sticky="w", padx=8, pady=5)
        currency.bind("<<ComboboxSelected>>", self.refresh_amount)

        ttk.Label(form, text="Dinero mostrado en el juego:").grid(
            row=1, column=0, sticky="w", pady=5
        )
        ttk.Entry(form, textvariable=self.amount_var, width=28).grid(
            row=1, column=1, sticky="w", padx=8, pady=5
        )

        self.current_label = ttk.Label(form, text="Saldo leído: —")
        self.current_label.grid(row=2, column=0, columnspan=2, sticky="w", pady=8)

        ttk.Separator(root).pack(fill="x", pady=12)
        ttk.Button(
            root, text="Guardar como archivo nuevo",
            command=self.save_as_new
        ).pack(anchor="w")

        ttk.Label(
            root,
            text="El programa valida longitud y CRC32. Nunca sobrescribe el archivo de origen.",
            wraplength=620
        ).pack(anchor="w", pady=(12, 4))
        ttk.Label(root, textvariable=self.status_var, wraplength=620).pack(anchor="w")

    def open_file(self):
        path = filedialog.askopenfilename(
            title="Seleccionar DATA.BIN extraído",
            filetypes=[("Archivos BIN", "*.BIN *.bin"), ("Todos los archivos", "*.*")]
        )
        if not path:
            return
        try:
            with open(path, "rb") as f:
                data = bytearray(f.read())
            internal, crc = validate_data(data)
        except (OSError, ValueError) as exc:
            messagebox.showerror("No se pudo abrir", str(exc))
            return

        self.source_path = os.path.abspath(path)
        self.source_data = data
        self.internal_value = internal
        self.file_var.set(os.path.basename(path))
        self.refresh_amount()
        self.status_var.set(
            f"Archivo válido · {len(data):,} bytes · CRC32 {crc:08X} · "
            f"offset del dinero 0x{MONEY_OFFSET:X}"
        )

    def refresh_amount(self, *_):
        if self.internal_value is None:
            return
        currency = CURRENCIES[self.currency_var.get()]
        self.amount_var.set(
            format_amount(self.internal_value, currency["multiplier"])
        )
        self.current_label.config(
            text=f"Saldo interno: {self.internal_value:,} · "
                 f"Saldo mostrado: {format_amount(self.internal_value, currency['multiplier'])} "
                 f"{currency['symbol']}"
        )

    def parse_amount(self):
        raw = self.amount_var.get().strip().replace(".", "").replace(",", ".")
        try:
            amount = Decimal(raw)
        except InvalidOperation:
            raise ValueError("Ingresá un importe numérico válido.")
        if not amount.is_finite() or amount < 0:
            raise ValueError("El importe debe ser un número positivo o cero.")

        multiplier = CURRENCIES[self.currency_var.get()]["multiplier"]
        internal = amount / Decimal(multiplier)
        if internal != internal.to_integral_value():
            raise ValueError(
                f"El importe debe ser divisible por {multiplier} "
                "según la escala interna de esta moneda."
            )
        value = int(internal)
        if value > UINT32_MAX:
            raise ValueError("El importe supera el máximo del campo de 32 bits.")
        return value

    def save_as_new(self):
        if self.source_data is None:
            messagebox.showwarning("Falta archivo", "Primero abrí un DATA.BIN.")
            return
        try:
            new_internal = self.parse_amount()
        except ValueError as exc:
            messagebox.showerror("Importe no válido", str(exc))
            return

        base, ext = os.path.splitext(self.source_path)
        suggested = base + "_MONEY_EDITED" + (ext or ".BIN")
        output = filedialog.asksaveasfilename(
            title="Guardar una copia modificada",
            initialfile=os.path.basename(suggested),
            initialdir=os.path.dirname(self.source_path),
            defaultextension=".BIN",
            filetypes=[("Archivos BIN", "*.BIN"), ("Todos los archivos", "*.*")]
        )
        if not output:
            return

        output = os.path.abspath(output)
        if os.path.normcase(output) == os.path.normcase(self.source_path):
            messagebox.showerror(
                "Operación cancelada",
                "No se permite sobrescribir el archivo original."
            )
            return
        if os.path.exists(output):
            messagebox.showerror(
                "Operación cancelada",
                "El archivo de destino ya existe. Elegí otro nombre para evitar sobrescrituras."
            )
            return

        try:
            result = bytearray(self.source_data)
            write_u32_be(result, MONEY_OFFSET, new_internal)
            result[CRC_OFFSET:CRC_OFFSET + 4] = b"\x00\x00\x00\x00"
            new_crc = calculate_crc32(result)
            write_u32_be(result, CRC_OFFSET, new_crc)

            # Reopen and validate the exact bytes before writing the output.
            checked_internal, checked_crc = validate_data(result)
            if checked_internal != new_internal or checked_crc != new_crc:
                raise ValueError("La comprobación posterior a la edición no coincide.")

            # Exclusive creation prevents replacing a file created in the meantime.
            with open(output, "xb") as f:
                f.write(result)

            self.status_var.set(
                f"Guardado: {output} · CRC32 {new_crc:08X} · "
                f"valor interno {new_internal:,}"
            )
            messagebox.showinfo(
                "Listo",
                "Se creó una copia modificada. El archivo original no fue alterado.\n\n"
                f"Nuevo saldo interno: {new_internal:,}\nCRC32: {new_crc:08X}"
            )
        except (OSError, ValueError) as exc:
            messagebox.showerror("Error al guardar", str(exc))


if __name__ == "__main__":
    MoneyEditor().mainloop()
