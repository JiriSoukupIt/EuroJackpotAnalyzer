import tkinter as tk
import threading
import time
import os
import math
from tkinter import ttk
from tkinter import messagebox
from tkinter import PhotoImage

from modules.diagnostics import get_diagnostics_data
from modules.database import get_database_info, get_all_draws
from modules.analysis import get_analysis_data
from modules.analysis import load_draws
from modules.smart_generator import generate_best_tickets
from modules.ticket_reports import save_best_tickets
from modules.trends import get_trends_data
from modules.graphs import create_all_graphs
from modules.downloader import download_history
from modules.importer import import_csv
from modules.filters import (
    DEFAULT_SETTINGS,
    save_filter_settings,
    load_filter_settings,
    evaluate_ticket,
)
from modules.config import (
    PROGRAM_NAME,
    PROGRAM_VERSION,
    AUTHOR,
    REPORTS_DIR,
)


def show_diagnostics():
    """Otevře diagnostiku v samostatném okně."""
    data = get_diagnostics_data()

    window = tk.Toplevel()
    style_window(window)

    window.title("Diagnostika projektu")
    window.geometry("600x500")
    window.resizable(False, False)

    title = ttk.Label(
        window,
        text="Diagnostika projektu",
        font=("Segoe UI", 18, "bold"),
    )
    title.pack(pady=(20, 20))

    info_frame = ttk.Frame(window)
    info_frame.pack(padx=40, fill="x")

    rows = [
        ("Databáze", data["database_name"]),
        ("Počet losování", data["draw_count"]),
        ("První losování", data["oldest_draw"]),
        ("Poslední losování", data["newest_draw"]),
        ("Duplicitní data", data["duplicate_dates"]),
        ("Vadný počet čísel", data["invalid_draws"]),
        ("Duplicity čísel v tahu", data["duplicate_numbers"]),
        ("Čísla mimo rozsah", data["invalid_ranges"]),
    ]

    for row, (name, value) in enumerate(rows):
        ttk.Label(
            info_frame,
            text=name,
            font=("Segoe UI", 10, "bold"),
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=10,
            pady=6,
        )

        ttk.Label(
            info_frame,
            text=str(value),
        ).grid(
            row=row,
            column=1,
            sticky="w",
            padx=20,
            pady=6,
        )

    if data["consistent"]:
        result_text = "✓ Databáze je konzistentní."
    else:
        result_text = "✗ Databáze obsahuje problémy."

    ttk.Label(
        window,
        text=result_text,
        font=("Segoe UI", 12, "bold"),
    ).pack(pady=25)

    ttk.Button(
        window,
        text="Zavřít",
        command=window.destroy,
        width=20,
    ).pack()

def show_last_draws():
    """Zobrazí posledních 20 losování v tabulce."""
    draws = get_all_draws()[:20]

    window = tk.Toplevel()
    style_window(window)

    window.title("Poslední losování")
    window.geometry("750x600")
    window.minsize(650, 450)

    title = ttk.Label(
        window,
        text="Poslední losování",
        font=("Segoe UI", 18, "bold"),
    )
    title.pack(pady=(20, 15))

    table_frame = ttk.Frame(window)
    table_frame.pack(
        padx=20,
        pady=10,
        fill="both",
        expand=True,
    )

    columns = ("date", "main", "euro")

    table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        height=20,
    )

    table.heading("date", text="Datum")
    table.heading("main", text="Hlavní čísla")
    table.heading("euro", text="Euročísla")

    table.column("date", width=130, anchor="center")
    table.column("main", width=300, anchor="center")
    table.column("euro", width=150, anchor="center")

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=table.yview,
    )

    table.configure(
        yscrollcommand=scrollbar.set,
    )

    table.pack(
        side="left",
        fill="both",
        expand=True,
    )

    scrollbar.pack(
        side="right",
        fill="y",
    )

    for draw in draws:
        main_numbers = (
            f"{draw['number_1']:02d} "
            f"{draw['number_2']:02d} "
            f"{draw['number_3']:02d} "
            f"{draw['number_4']:02d} "
            f"{draw['number_5']:02d}"
        )

        euro_numbers = (
            f"{draw['euro_1']:02d} "
            f"{draw['euro_2']:02d}"
        )

        table.insert(
            "",
            "end",
            values=(
                draw["draw_date"],
                main_numbers,
                euro_numbers,
            ),
        )

    ttk.Button(
        window,
        text="Zavřít",
        command=window.destroy,
        width=20,
    ).pack(pady=15)

def show_about():
    """Zobrazí informace o programu."""
    messagebox.showinfo(
        "O programu",
        f"{PROGRAM_NAME} v{PROGRAM_VERSION}\n\n"
        "Autor: Jiří Soukup\n\n"
        "Statistická analýza historických losování "
        "EuroJackpotu.\n\n"
        "Program nepředpovídá budoucí losování "
        "a nezvyšuje pravděpodobnost výhry.",
    )

def show_analysis():
    """Zobrazí základní statistickou analýzu v GUI."""
    data = get_analysis_data()

    window = tk.Toplevel()
    style_window(window)

    window.title("Statistická analýza")

    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    window_width = min(850, max(680, screen_width - 120))
    window_height = min(680, max(500, screen_height - 140))

    window.geometry(f"{window_width}x{window_height}")
    window.minsize(650, 460)

    title = ttk.Label(
        window,
        text="Statistická analýza",
        font=("Segoe UI", 18, "bold"),
    )
    title.pack(pady=(12, 4))

    info = ttk.Label(
        window,
        text=(
            f"Analyzováno losování: {data['draw_count']}   |   "
            f"{data['oldest_draw']} až {data['newest_draw']}"
        ),
    )
    info.pack(pady=(0, 8))

    notebook = ttk.Notebook(window)
    notebook.pack(
        padx=15,
        pady=6,
        fill="both",
        expand=True,
    )

    def create_frequency_tab(tab_title, number_title, rows):
        """Vytvoří tabulku se svislým rolováním."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=tab_title)

        table_frame = ttk.Frame(frame)
        table_frame.pack(
            padx=12,
            pady=12,
            fill="both",
            expand=True,
        )

        table = ttk.Treeview(
            table_frame,
            columns=("position", "number", "count"),
            show="headings",
            height=10,
        )

        table.heading("position", text="Pořadí")
        table.heading("number", text=number_title)
        table.heading("count", text="Počet výskytů")

        table.column("position", width=100, anchor="center")
        table.column("number", width=150, anchor="center")
        table.column("count", width=180, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table.yview,
        )
        table.configure(yscrollcommand=scrollbar.set)

        table.pack(
            side="left",
            fill="both",
            expand=True,
        )
        scrollbar.pack(
            side="right",
            fill="y",
        )

        for position, (number, count) in enumerate(rows, start=1):
            table.insert(
                "",
                "end",
                values=(position, f"{number:02d}", count),
            )

        return table

    most_table = create_frequency_tab(
        "Nejčastější čísla",
        "Číslo",
        data["main_frequencies"],
    )

    least_table = create_frequency_tab(
        "Nejméně častá",
        "Číslo",
        data["least_main_frequencies"],
    )

    euro_table = create_frequency_tab(
        "Euročísla",
        "Euročíslo",
        data["euro_frequencies"],
    )

    # Kolečko myši roluje tabulku, nad kterou je kurzor.
    for table in (most_table, least_table, euro_table):
        table.bind(
            "<MouseWheel>",
            lambda event, tree=table: tree.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units",
            ),
        )

    ttk.Label(
        window,
        text=(
            "Historické četnosti nepředpovídají "
            "budoucí losování."
        ),
    ).pack(pady=(3, 6))

    ttk.Button(
        window,
        text="Zavřít",
        command=window.destroy,
        width=20,
    ).pack(pady=(0, 10))

def show_trends():
    """Zobrazí trendy čísel v GUI."""
    data = get_trends_data(20)

    window = tk.Toplevel()
    style_window(window)

    window.title("Trendy čísel")
    window.geometry("850x650")
    window.minsize(750, 550)

    title = ttk.Label(
        window,
        text="Trendy čísel",
        font=("Segoe UI", 18, "bold"),
    )
    title.pack(pady=(20, 5))

    ttk.Label(
        window,
        text=(
            f"Analýza posledních {data['draw_count']} losování"
        ),
    ).pack(pady=(0, 15))

    notebook = ttk.Notebook(window)
    notebook.pack(
        padx=20,
        pady=10,
        fill="both",
        expand=True,
    )

    trend_tables = []

    def create_trend_tab(
        tab_name,
        main_data,
        euro_data,
        value_title,
        signed=False,
    ):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=tab_name)

        tables = ttk.Frame(frame)
        tables.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15,
        )

        # HLAVNÍ ČÍSLA
        main_frame = ttk.LabelFrame(
            tables,
            text="Hlavní čísla",
        )
        main_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 8),
        )

        main_table = ttk.Treeview(
            main_frame,
            columns=("position", "number", "value"),
            show="headings",
        )

        main_table.heading("position", text="Pořadí")
        main_table.heading("number", text="Číslo")
        main_table.heading("value", text=value_title)

        main_table.column(
            "position",
            width=70,
            anchor="center",
        )
        main_table.column(
            "number",
            width=80,
            anchor="center",
        )
        main_table.column(
            "value",
            width=120,
            anchor="center",
        )

        main_table.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5,
        )

        for position, (number, value) in enumerate(
            main_data,
            start=1,
        ):
            displayed_value = (
                f"{value:+d}" if signed else value
            )

            main_table.insert(
                "",
                "end",
                values=(
                    position,
                    f"{number:02d}",
                    displayed_value,
                ),
            )

        trend_tables.append(main_table)

        # EUROČÍSLA
        euro_frame = ttk.LabelFrame(
            tables,
            text="Euročísla",
        )
        euro_frame.pack(
            side="right",
            fill="both",
            expand=True,
            padx=(8, 0),
        )

        euro_table = ttk.Treeview(
            euro_frame,
            columns=("position", "number", "value"),
            show="headings",
        )

        euro_table.heading("position", text="Pořadí")
        euro_table.heading("number", text="Číslo")
        euro_table.heading("value", text=value_title)

        euro_table.column(
            "position",
            width=70,
            anchor="center",
        )
        euro_table.column(
            "number",
            width=80,
            anchor="center",
        )
        euro_table.column(
            "value",
            width=120,
            anchor="center",
        )

        euro_table.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5,
        )

        for position, (number, value) in enumerate(
            euro_data,
            start=1,
        ):
            displayed_value = (
                f"{value:+d}" if signed else value
            )

            euro_table.insert(
                "",
                "end",
                values=(
                    position,
                    f"{number:02d}",
                    displayed_value,
                ),
            )

        trend_tables.append(euro_table)

    create_trend_tab(
        "Žhavá",
        data["hot_main"],
        data["hot_euro"],
        "Výskytů",
    )

    create_trend_tab(
        "Studená",
        data["cold_main"],
        data["cold_euro"],
        "Výskytů",
    )

    create_trend_tab(
        "Nejdéle nepadla",
        data["overdue_main"],
        data["overdue_euro"],
        "Tahů",
    )

    create_trend_tab(
        "Rostoucí",
        data["rising_main"],
        data["rising_euro"],
        "Změna",
        signed=True,
    )

    create_trend_tab(
        "Klesající",
        data["falling_main"],
        data["falling_euro"],
        "Změna",
        signed=True,
    )

    # Rolování pro klasické kolečko i Windows precision touchpad.
    # Touchpad často posílá malé hodnoty delta (např. +/-1 až +/-119),
    # proto je nesmíme dělit 120 a převést na int -> vznikla by nula.
    def scroll_tree(event, tree):
        if event.delta == 0:
            return "break"

        if abs(event.delta) >= 120:
            units = -int(event.delta / 120)
        else:
            units = -1 if event.delta > 0 else 1

        tree.yview_scroll(units, "units")
        return "break"

    for tree in trend_tables:
        tree.bind(
            "<MouseWheel>",
            lambda event, current_tree=tree: scroll_tree(event, current_tree),
        )

    ttk.Label(
        window,
        text=(
            "Trendy vycházejí z historických výsledků "
            "a nepředpovídají budoucí losování."
        ),
    ).pack(pady=(5, 10))

    ttk.Button(
        window,
        text="Zavřít",
        command=window.destroy,
        width=20,
    ).pack(pady=(0, 20))


def show_graphs():
    """Vytvoří a zobrazí grafy přímo v GUI."""
    try:
        graph_files = create_all_graphs()

    except Exception as error:
        messagebox.showerror(
            "Chyba",
            f"Grafy se nepodařilo vytvořit.\n\n{error}",
        )
        return

    window = tk.Toplevel()
    style_window(window)

    window.title("Grafy")

    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()

    window_width = min(1300, screen_width - 100)
    window_height = min(850, screen_height - 120)

    window.geometry(
        f"{window_width}x{window_height}"
    )
    window.minsize(800, 600)

    title = ttk.Label(
        window,
        text="Grafy EuroJackpot",
        font=("Segoe UI", 18, "bold"),
    )
    title.pack(pady=(15, 5))

    notebook = ttk.Notebook(window)
    notebook.pack(
        padx=15,
        pady=10,
        fill="both",
        expand=True,
    )

    tab_names = [
        "Hlavní čísla",
        "Euročísla",
        "Rozdělení součtů",
    ]

    # Musíme uchovat odkazy na obrázky.
    window.graph_images = []

    for tab_name, graph_file in zip(
        tab_names,
        graph_files,
    ):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=tab_name)

        image = PhotoImage(file=str(graph_file))

        # Zmenšení PNG podle skutečně dostupné plochy okna.
        # math.ceil je důležitý: obyčejné // může vrátit příliš
        # malý faktor a část grafu pak na menším displeji zmizí.
        max_width = max(500, window_width - 80)
        max_height = max(280, window_height - 210)

        width_factor = max(
            1,
            math.ceil(image.width() / max_width),
        )

        height_factor = max(
            1,
            math.ceil(image.height() / max_height),
        )

        factor = max(
            width_factor,
            height_factor,
        )

        if factor > 1:
            image = image.subsample(
                factor,
                factor,
            )

        window.graph_images.append(image)

        label = ttk.Label(
            frame,
            image=image,
        )
        label.pack(
            padx=10,
            pady=10,
            expand=True,
        )

    ttk.Label(
        window,
        text=(
            "Grafy vycházejí z celé dostupné "
            "historie losování."
        ),
    ).pack(pady=(0, 5))

    ttk.Button(
        window,
        text="Zavřít",
        command=window.destroy,
        width=20,
    ).pack(pady=(5, 15))


def show_filters():
    """Zobrazí nastavení filtrů tiketů."""
    settings = DEFAULT_SETTINGS

    window = tk.Toplevel()
    style_window(window)

    window.title("Filtry tiketů")

    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()

    window_width = min(900, max(760, screen_width - 80))
    window_height = min(700, max(520, screen_height - 120))

    window.geometry(f"{window_width}x{window_height}")
    window.minsize(720, 500)

    ttk.Label(
        window,
        text="Filtry tiketů",
        font=("Segoe UI", 18, "bold"),
    ).pack(pady=(10, 2))

    ttk.Label(
        window,
        text="Zapnutí filtrů a jejich základní nastavení",
    ).pack(pady=(0, 6))

    # --------------------------------------------------
    # ROLOVATELNÝ OBSAH
    # --------------------------------------------------

    scroll_container = ttk.Frame(window)
    scroll_container.pack(
        fill="both",
        expand=True,
        padx=12,
        pady=(0, 8),
    )

    canvas = tk.Canvas(
        scroll_container,
        bg="#151515",
        highlightthickness=0,
        bd=0,
    )

    scrollbar = ttk.Scrollbar(
        scroll_container,
        orient="vertical",
        command=canvas.yview,
    )

    canvas.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    main_frame = ttk.Frame(canvas)
    canvas_window = canvas.create_window(
        (0, 0),
        window=main_frame,
        anchor="nw",
    )

    def update_scroll_region(_event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def fit_content_width(event):
        canvas.itemconfigure(canvas_window, width=event.width)

    main_frame.bind("<Configure>", update_scroll_region)
    canvas.bind("<Configure>", fit_content_width)

    def mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def bind_mousewheel(_event=None):
        canvas.bind_all("<MouseWheel>", mousewheel)

    def unbind_mousewheel(_event=None):
        canvas.unbind_all("<MouseWheel>")

    canvas.bind("<Enter>", bind_mousewheel)
    canvas.bind("<Leave>", unbind_mousewheel)

    content = ttk.Frame(main_frame)
    content.pack(
        fill="x",
        padx=8,
        pady=4,
    )

    # --------------------------------------------------
    # ZAPNUTÍ / VYPNUTÍ FILTRŮ
    # --------------------------------------------------

    switches_frame = ttk.LabelFrame(
        content,
        text="Aktivní filtry",
    )
    switches_frame.pack(
        fill="x",
        pady=(0, 8),
    )

    filter_definitions = [
        ("Součet čísel", "enable_sum"),
        ("Lichá / sudá", "enable_odd_even"),
        ("Nízká / vysoká", "enable_low_high"),
        ("Po sobě jdoucí čísla", "enable_consecutive"),
        ("Rozpětí čísel", "enable_range"),
        ("Desítkové skupiny", "enable_decades"),
        (
            "Opakování z posledního tahu",
            "enable_repeat_last_draw",
        ),
    ]

    switch_vars = {}

    for index, (text, attribute) in enumerate(filter_definitions):
        variable = tk.BooleanVar(
            value=getattr(settings, attribute)
        )
        switch_vars[attribute] = variable

        row = index // 4
        column = index % 4

        ttk.Checkbutton(
            switches_frame,
            text=text,
            variable=variable,
        ).grid(
            row=row,
            column=column,
            sticky="w",
            padx=12,
            pady=5,
        )

    for column in range(4):
        switches_frame.columnconfigure(column, weight=1)

    # --------------------------------------------------
    # ČÍSELNÉ HODNOTY
    # --------------------------------------------------

    values_frame = ttk.LabelFrame(
        content,
        text="Hodnoty filtrů",
    )
    values_frame.pack(
        fill="x",
        pady=(0, 8),
    )

    value_definitions = [
        ("Minimální součet", "minimum_sum"),
        ("Maximální součet", "maximum_sum"),
        (
            "Nejdelší řada po sobě",
            "maximum_consecutive_run",
        ),
        (
            "Maximum opakovaných z posledního tahu",
            "maximum_repeated_from_last_draw",
        ),
        ("Minimální rozpětí", "minimum_range"),
        ("Maximální rozpětí", "maximum_range"),
        (
            "Maximum čísel v jedné desítce",
            "maximum_numbers_in_one_decade",
        ),
    ]

    value_vars = {}

    for index, (text, attribute) in enumerate(value_definitions):
        row = index // 2
        pair_column = (index % 2) * 2

        ttk.Label(
            values_frame,
            text=text,
        ).grid(
            row=row,
            column=pair_column,
            sticky="w",
            padx=(12, 6),
            pady=5,
        )

        variable = tk.StringVar(
            value=str(getattr(settings, attribute))
        )
        value_vars[attribute] = variable

        ttk.Entry(
            values_frame,
            textvariable=variable,
            width=8,
        ).grid(
            row=row,
            column=pair_column + 1,
            padx=(0, 12),
            pady=5,
        )

    values_frame.columnconfigure(0, weight=1)
    values_frame.columnconfigure(2, weight=1)

    # --------------------------------------------------
    # TEST VLASTNÍHO TIKETU
    # --------------------------------------------------

    test_frame = ttk.LabelFrame(
        content,
        text="Test vlastního tiketu",
    )
    test_frame.pack(
        fill="x",
        pady=(0, 8),
    )

    ttk.Label(
        test_frame,
        text="Zadej 5 hlavních čísel:",
    ).grid(
        row=0,
        column=0,
        padx=15,
        pady=6,
        sticky="w",
    )

    ticket_var = tk.StringVar()

    ticket_entry = ttk.Entry(
        test_frame,
        textvariable=ticket_var,
        width=30,
    )
    ticket_entry.grid(
        row=0,
        column=1,
        padx=10,
        pady=6,
        sticky="ew",
    )

    result_label = ttk.Label(
        test_frame,
        text="",
        justify="left",
    )
    result_label.grid(
        row=1,
        column=0,
        columnspan=3,
        padx=15,
        pady=(4, 8),
        sticky="w",
    )

    test_frame.columnconfigure(1, weight=1)

    def test_ticket():
        try:
            parts = (
                ticket_var
                .get()
                .replace(",", " ")
                .split()
            )

            numbers = [int(value) for value in parts]

            # Nejdřív přeneseme hodnoty z GUI do settings,
            # aby test používal právě to, co je teď v okně.
            for attribute, variable in switch_vars.items():
                setattr(settings, attribute, variable.get())

            for attribute, variable in value_vars.items():
                setattr(settings, attribute, int(variable.get()))

            result = evaluate_ticket(
                numbers,
                settings,
            )

            lines = []

            for name, passed, message in result["checks"]:
                symbol = "✓" if passed else "✗"
                lines.append(
                    f"{symbol} {name}: {message}"
                )

            lines.append("")
            lines.append(
                f"Výsledek: "
                f"{result['passed_count']} / "
                f"{result['total_count']} filtrů splněno"
            )

            if result["passed"]:
                lines.append(
                    "Tiket prošel všemi aktivními filtry."
                )
            else:
                lines.append(
                    "Tiket neprošel všemi aktivními filtry."
                )

            result_label.config(text="\n".join(lines))
            update_scroll_region()

        except ValueError as error:
            messagebox.showerror(
                "Neplatný tiket",
                str(error),
            )

    ttk.Button(
        test_frame,
        text="Vyhodnotit",
        command=test_ticket,
        width=15,
    ).grid(
        row=0,
        column=2,
        padx=10,
        pady=6,
    )

    # --------------------------------------------------
    # ULOŽENÍ / ZAVŘENÍ - HNED POD TESTEM
    # --------------------------------------------------

    def save_settings_from_gui():
        try:
            for attribute, variable in switch_vars.items():
                setattr(
                    settings,
                    attribute,
                    variable.get(),
                )

            for attribute, variable in value_vars.items():
                setattr(
                    settings,
                    attribute,
                    int(variable.get()),
                )

            save_filter_settings(settings)

            messagebox.showinfo(
                "Filtry tiketů",
                "Nastavení filtrů bylo uloženo.",
            )

        except ValueError:
            messagebox.showerror(
                "Chyba",
                "Číselné hodnoty musí obsahovat celé číslo.",
            )

    buttons = ttk.Frame(content)
    buttons.pack(
        pady=(2, 8),
    )

    ttk.Button(
        buttons,
        text="Uložit nastavení",
        command=save_settings_from_gui,
        width=20,
    ).grid(
        row=0,
        column=0,
        padx=10,
    )

    ttk.Button(
        buttons,
        text="Zavřít",
        command=window.destroy,
        width=20,
    ).grid(
        row=0,
        column=1,
        padx=10,
    )

    window.after(50, update_scroll_region)


def show_smart_generator():
    """Otevře chytrý generátor tiketů."""

    window = tk.Toplevel()
    style_window(window)

    window.title("Chytrý generátor tiketů")
    screen_height = window.winfo_screenheight()
    window_height = min(800, screen_height - 80)

    window.geometry(f"1000x{window_height}")
    window.minsize(900, 750)

    ttk.Label(
        window,
        text="Chytrý generátor tiketů",
        font=("Segoe UI", 18, "bold"),
    ).pack(pady=(20, 5))

    ttk.Label(
        window,
        text=(
            "Generuje tisíce kombinací, kontroluje je filtry "
            "a vybírá statisticky nejlépe hodnocené."
        ),
    ).pack(pady=(0, 20))

    # --------------------------------------------------
    # NASTAVENÍ
    # --------------------------------------------------

    settings_frame = ttk.LabelFrame(
        window,
        text="Nastavení generování",
    )
    settings_frame.pack(
        padx=30,
        pady=10,
        fill="x",
    )

    ttk.Label(
        settings_frame,
        text="Počet kandidátů:",
    ).grid(
        row=0,
        column=0,
        padx=15,
        pady=10,
        sticky="w",
    )

    candidate_var = tk.StringVar(value="25000")

    ttk.Entry(
        settings_frame,
        textvariable=candidate_var,
        width=12,
    ).grid(
        row=0,
        column=1,
        padx=10,
        pady=10,
    )

    ttk.Label(
        settings_frame,
        text="Počet výsledných tiketů:",
    ).grid(
        row=0,
        column=2,
        padx=15,
        pady=10,
        sticky="w",
    )

    result_var = tk.StringVar(value="6")

    ttk.Entry(
        settings_frame,
        textvariable=result_var,
        width=8,
    ).grid(
        row=0,
        column=3,
        padx=10,
        pady=10,
    )

    # --------------------------------------------------
    # STAV
    # --------------------------------------------------

    status_var = tk.StringVar(
        value="Připraveno ke generování."
    )

    ttk.Label(
        window,
        textvariable=status_var,
        font=("Segoe UI", 10, "bold"),
    ).pack(pady=(10, 5))

    progress = ttk.Progressbar(
        window,
        mode="indeterminate",
        length=500,
    )
    progress.pack(pady=(0, 15))

    # --------------------------------------------------
    # TABULKA VÝSLEDKŮ
    # --------------------------------------------------

    table_frame = ttk.Frame(window)
    table_frame.pack(
        padx=30,
        pady=10,
        fill="both",
        expand=False,
    )

    columns = (
        "position",
        "main",
        "euro",
        "score",
        "sum",
        "filters",
    )

    table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
    )

    table.heading("position", text="#")
    table.heading("main", text="Hlavní čísla")
    table.heading("euro", text="Euro")
    table.heading("score", text="Skóre")
    table.heading("sum", text="Součet")
    table.heading("filters", text="Filtry")

    table.column("position", width=40, anchor="center")
    table.column("main", width=220, anchor="center")
    table.column("euro", width=100, anchor="center")
    table.column("score", width=90, anchor="center")
    table.column("sum", width=80, anchor="center")
    table.column("filters", width=80, anchor="center")

    table.pack(
        fill="both",
        expand=True,
    )

    last_tickets = []
    last_candidate_count = 0

    def save_report():
        if not last_tickets:
            messagebox.showwarning(
                "Uložit report",
                "Nejprve spusť generování tiketů.",
            )
            return

        try:
            draws = load_draws()

            report = save_best_tickets(
                tickets=last_tickets,
                candidate_count=last_candidate_count,
                draw_count=len(draws),
                last_draw_date=draws[0]["date"],
            )

            messagebox.showinfo(
                "Report uložen",
                f"Report byl uložen do:\n\n{report}",
            )

        except Exception as error:
            messagebox.showerror(
                "Chyba",
                f"Report se nepodařilo uložit.\n\n{error}",
            )


    # --------------------------------------------------
    # VÝPOČET
    # --------------------------------------------------

    def generation_finished(

        tickets,
        statistics,
        elapsed_time,
        candidate_count,
    ):
        nonlocal last_tickets, last_candidate_count

        last_tickets = tickets
        last_candidate_count = candidate_count

        progress.stop()

        for item in table.get_children():
            table.delete(item)

        for position, ticket in enumerate(
            tickets,
            start=1,
        ):
            main_text = " ".join(
                f"{number:02d}"
                for number in ticket["main_numbers"]
            )

            euro_text = " ".join(
                f"{number:02d}"
                for number in ticket["euro_numbers"]
            )

            table.insert(
                "",
                "end",
                values=(
                    position,
                    main_text,
                    euro_text,
                    f"{ticket['total_score']:.1f}",
                    ticket["ticket_sum"],
                    (
                        f"{ticket['filters_passed']}/"
                        f"{ticket['filters_total']}"
                    ),
                ),
            )

        status_var.set(
            f"Hotovo za {elapsed_time:.1f} s   |   "
            f"Pokusů: {statistics['attempts']:,}   |   "
            f"Přijato: {statistics['accepted']:,}   |   "
            f"Vyřazeno: {statistics['rejected']:,}"
        )

        generate_button.config(state="normal")

    def generation_error(error):
        progress.stop()
        generate_button.config(state="normal")

        status_var.set("Generování selhalo.")

        messagebox.showerror(
            "Chyba generování",
            str(error),
        )

    def worker(candidate_count, result_count):
        try:
            start_time = time.perf_counter()

            draws = load_draws()

            if not draws:
                raise ValueError(
                    "Databáze neobsahuje žádná losování."
                )

            tickets, statistics = generate_best_tickets(
                draws=draws,
                candidate_count=candidate_count,
                result_count=result_count,
            )

            elapsed_time = (
                time.perf_counter() - start_time
            )

            window.after(
                0,
                generation_finished,
                tickets,
                statistics,
                elapsed_time,
                candidate_count,
            )

        except Exception as error:
            window.after(
                0,
                generation_error,
                error,
            )

    def start_generation():
        try:
            candidate_count = int(candidate_var.get())
            result_count = int(result_var.get())

            if candidate_count < 1:
                raise ValueError(
                    "Počet kandidátů musí být alespoň 1."
                )

            if result_count < 1:
                raise ValueError(
                    "Počet výsledných tiketů musí být alespoň 1."
                )

            if result_count > candidate_count:
                raise ValueError(
                    "Počet výsledných tiketů nesmí být "
                    "vyšší než počet kandidátů."
                )

        except ValueError as error:
            messagebox.showerror(
                "Neplatné nastavení",
                str(error),
            )
            return

        generate_button.config(state="disabled")

        status_var.set(
            f"Generuji a hodnotím {candidate_count:,} "
            "kandidátů..."
        )

        progress.start(10)

        thread = threading.Thread(
            target=worker,
            args=(
                candidate_count,
                result_count,
            ),
            daemon=True,
        )

        thread.start()

    def open_reports_folder():
        """Otevře složku s uloženými reporty."""
        reports_folder = REPORTS_DIR / "tickets"
        reports_folder.mkdir(parents=True, exist_ok=True)
        os.startfile(reports_folder)

    # --------------------------------------------------
    # TLAČÍTKA
    # --------------------------------------------------

    buttons = ttk.Frame(window)
    buttons.pack(pady=20)

    generate_button = ttk.Button(
        buttons,
        text="GENEROVAT",
        command=start_generation,
        width=20,
        style="Action.TButton",
    )
    generate_button.grid(
        row=0,
        column=0,
        padx=10,
    )

    ttk.Button(
        buttons,
        text="Uložit report",
        command=save_report,
        width=20,
        style="Action.TButton",
    ).grid(
        row=0,
        column=1,
        padx=10,
    )

    ttk.Button(
        buttons,
        text="Otevřít reporty",
        command=open_reports_folder,
        width=20,
        style="Action.TButton",
    ).grid(
        row=0,
        column=2,
        padx=10,
    )

    ttk.Button(
        buttons,
        text="Zavřít",
        command=window.destroy,
        width=20,
        style="Action.TButton",
    ).grid(
        row=0,
        column=3,
        padx=10,
    )


def setup_theme(root):
    """Nastaví tmavý černo-zlatý vzhled aplikace."""

    BG = "#151515"
    PANEL = "#202020"
    PANEL_HOVER = "#292929"
    GOLD = "#e3ad32"
    TEXT = "#f2f2f2"
    MUTED = "#b8b8b8"

    root.configure(bg=BG)

    style = ttk.Style(root)

    # Na Windows dovolí Tkinteru skutečně měnit barvy ttk prvků.
    style.theme_use("clam")

    style.configure(
        ".",
        background=BG,
        foreground=TEXT,
        font=("Segoe UI", 10),
    )

    style.configure(
        "TFrame",
        background=BG,
    )

    style.configure(
        "Panel.TFrame",
        background=PANEL,
    )

    style.configure(
        "TLabel",
        background=BG,
        foreground=TEXT,
    )

    style.configure(
        "Title.TLabel",
        background=BG,
        foreground=GOLD,
        font=("Segoe UI", 26, "bold"),
    )

    style.configure(
        "Version.TLabel",
        background=BG,
        foreground=GOLD,
        font=("Segoe UI", 13, "bold"),
    )

    style.configure(
        "Subtitle.TLabel",
        background=BG,
        foreground=TEXT,
        font=("Segoe UI", 11),
    )

    style.configure(
        "Muted.TLabel",
        background=BG,
        foreground=MUTED,
        font=("Segoe UI", 9),
    )

    style.configure(
        "Gold.TLabel",
        background=BG,
        foreground=GOLD,
        font=("Segoe UI", 10, "bold"),
    )

    style.configure(
        "TButton",
        background="#202020",
        foreground="#ffffff",
        bordercolor="#d9a520",
        lightcolor="#d9a520",
        darkcolor="#d9a520",
        font=("Segoe UI", 10),
        padding=(10, 7),
    )

    style.map(
        "TButton",
        background=[
            ("active", "#303030"),
            ("pressed", "#3a3a3a"),
        ],
        foreground=[
            ("active", GOLD),
            ("pressed", "#ffffff"),
        ],
    )

    style.configure(
        "Main.TButton",
        background=PANEL,
        foreground=TEXT,
        bordercolor=GOLD,
        lightcolor=GOLD,
        darkcolor=GOLD,
        font=("Segoe UI", 12, "bold"),
        padding=(15, 12),
    )

    style.configure(
        "TEntry",
        fieldbackground="#262626",
        foreground="#ffffff",
        insertcolor="#ffffff",
        bordercolor="#6d541d",
        lightcolor="#6d541d",
        darkcolor="#6d541d",
        padding=5,
    )

    style.map(
        "TEntry",
        fieldbackground=[
            ("focus", "#303030"),
        ],
        bordercolor=[
            ("focus", GOLD),
        ],
    )

    style.map(
        "Main.TButton",
        background=[
            ("active", PANEL_HOVER),
            ("pressed", "#333333"),
        ],
        foreground=[
            ("active", GOLD),
        ],
    )

    style.configure(
        "Exit.TButton",
        background="#303030",
        foreground=GOLD,
        bordercolor="#555555",
        font=("Segoe UI", 10, "bold"),
        padding=(12, 8),
    )

    style.map(
        "Exit.TButton",
        background=[
            ("active", "#3a3a3a"),
        ],
        foreground=[
            ("active", GOLD),
        ],
    )

    style.configure(
        "TLabelframe",
        background=BG,
        foreground=GOLD,
        bordercolor="#6d541d",
    )

    style.configure(
        "TLabelframe.Label",
        background=BG,
        foreground=GOLD,
        font=("Segoe UI", 10, "bold"),
    )

    style.configure(
        "Action.TButton",
        background="#202020",
        foreground="#ffffff",
        bordercolor="#d9a520",
        lightcolor="#d9a520",
        darkcolor="#d9a520",
        font=("Segoe UI", 10),
        padding=(10, 7),
    )

    style.map(
        "Action.TButton",
        background=[
            ("active", "#303030"),
            ("pressed", "#3a3a3a"),
        ],
        foreground=[
            ("active", "#e3ad32"),
            ("pressed", "#ffffff"),
        ],
    )

    # --------------------------------------------------
    # ZÁLOŽKY
    # --------------------------------------------------

    style.configure(
        "TNotebook",
        background=BG,
        borderwidth=0,
    )

    style.configure(
        "TNotebook.Tab",
        background=PANEL,
        foreground=TEXT,
        font=("Segoe UI", 10, "bold"),
        padding=(14, 8),
    )

    style.map(
        "TNotebook.Tab",
        background=[
            ("selected", GOLD),
            ("active", PANEL_HOVER),
        ],
        foreground=[
            ("selected", "#151515"),
            ("active", GOLD),
        ],
    )

    # --------------------------------------------------
    # TABULKY
    # --------------------------------------------------

    style.configure(
        "Treeview",
        background=PANEL,
        fieldbackground=PANEL,
        foreground=TEXT,
        bordercolor="#6d541d",
        lightcolor="#6d541d",
        darkcolor="#6d541d",
        rowheight=28,
        font=("Segoe UI", 10),
    )

    style.map(
        "Treeview",
        background=[
            ("selected", "#6d541d"),
        ],
        foreground=[
            ("selected", "#ffffff"),
        ],
    )

    style.configure(
        "Treeview.Heading",
        background="#292929",
        foreground=GOLD,
        font=("Segoe UI", 10, "bold"),
        padding=7,
        relief="flat",
    )

    style.map(
        "Treeview.Heading",
        background=[
            ("active", "#353535"),
        ],
        foreground=[
            ("active", GOLD),
        ],
    )

    return {
        "bg": BG,
        "panel": PANEL,
        "gold": GOLD,
        "text": TEXT,
        "muted": MUTED,
    }
def style_window(window):
    """Nastaví jednotný vzhled pomocných oken."""
    window.configure(bg="#151515")

def update_draws(root, database_info_label, status_label):
    """Stáhne aktuální historii a doplní nová losování do databáze."""

    def worker():
        try:
            root.after(
                0,
                lambda: status_label.config(
                    text="Aktualizuji losování, čekej..."
                ),
            )

            csv_file = download_history()

            added, duplicates, errors = import_csv(csv_file)

            info = get_database_info()

            root.after(
                0,
                lambda: database_info_label.config(
                    text=(
                        f"Počet losování: {info['draw_count']}      "
                        f"Poslední losování: {info['last_draw_date']}"
                    )
                ),
            )

            root.after(
                0,
                lambda: status_label.config(
                    text=(
                        f"Databáze: OK   |   "
                        f"Losování: {info['draw_count']}   |   "
                        f"Poslední: {info['last_draw_date']}"
                    )
                ),
            )

            if added == 0:
                message = (
                    "Databáze je aktuální.\n\n"
                    f"Nová losování: {added}\n"
                    f"Existující losování: {duplicates}\n"
                    f"Chybné řádky: {errors}"
                )
            else:
                message = (
                    "Aktualizace dokončena.\n\n"
                    f"Nově přidaná losování: {added}\n"
                    f"Existující losování: {duplicates}\n"
                    f"Chybné řádky: {errors}\n\n"
                    f"Poslední losování: {info['last_draw_date']}"
                )

            root.after(
                0,
                lambda: messagebox.showinfo(
                    "Aktualizace losování",
                    message,
                ),
            )

        except Exception as error:
            root.after(
                0,
                lambda: messagebox.showerror(
                    "Aktualizace selhala",
                    str(error),
                ),
            )

            root.after(
                0,
                lambda: status_label.config(
                    text="Aktualizace losování selhala."
                ),
            )

    thread = threading.Thread(
        target=worker,
        daemon=True,
    )
    thread.start()

def create_main_window():
    """Vytvoří hlavní okno aplikace."""

    root = tk.Tk()
    colors = setup_theme(root)

    root.title(f"{PROGRAM_NAME} v{PROGRAM_VERSION}")
    root.geometry("1000x760")
    root.minsize(900, 700)

    # --------------------------------------------------
    # STYL
    # --------------------------------------------------

    style = ttk.Style(root)

    style.configure(
        "Title.TLabel",
        font=("Segoe UI", 24, "bold"),
    )

    style.configure(
        "Subtitle.TLabel",
        font=("Segoe UI", 11),
    )

    style.configure(
        "Main.TButton",
        font=("Segoe UI", 11),
        padding=10,
    )

    style.configure(
        "Status.TLabel",
        font=("Segoe UI", 9),
    )

    # --------------------------------------------------
    # DATA O DATABÁZI
    # --------------------------------------------------

    info = get_database_info()

    # --------------------------------------------------
    # HLAVIČKA
    # --------------------------------------------------

    header_frame = ttk.Frame(root)
    header_frame.pack(
        fill="x",
        padx=40,
        pady=(30, 10),
    )

    title = ttk.Label(
        header_frame,
        text=f"{PROGRAM_NAME}",
        style="Title.TLabel",
    )
    title.pack()

    version = ttk.Label(
        header_frame,
        text=f"Verze {PROGRAM_VERSION}",
        style="Subtitle.TLabel",
    )
    version.pack(pady=(2, 8))

    description = ttk.Label(
        header_frame,
        text=(
            "Statistická analýza historických losování "
            "EuroJackpotu"
        ),
        style="Subtitle.TLabel",
    )
    description.pack()

    author = ttk.Label(
        header_frame,
        text=f"Autor: {AUTHOR}",
    )
    author.pack(pady=(8, 0))

    # --------------------------------------------------
    # INFORMACE O DATABÁZI
    # --------------------------------------------------

    database_frame = ttk.LabelFrame(
        root,
        text="▰  Databáze",
    )
    database_frame.pack(
        fill="x",
        padx=80,
        pady=(15, 20),
    )

    database_info = ttk.Label(
        database_frame,
        text=(
            f"Počet losování: {info['draw_count']}      "
            f"Poslední losování: {info['last_draw_date']}"
        ),
        font=("Segoe UI", 11, "bold"),
    )

    database_info.pack(
        padx=20,
        pady=12,
    )

    # --------------------------------------------------
    # HLAVNÍ NABÍDKA
    # --------------------------------------------------

    menu_frame = ttk.LabelFrame(
        root,
        text="Hlavní nabídka",
    )

    menu_frame.pack(
        padx=80,
        pady=10,
        fill="both",
        expand=True,
    )

    for column in range(2):
        menu_frame.columnconfigure(
            column,
            weight=1,
        )

    ttk.Button(
        menu_frame,
        text="▥   STATISTICKÁ ANALÝZA",
        command=show_analysis,
        style="Main.TButton",
    ).grid(
        row=0,
        column=0,
        padx=15,
        pady=12,
        sticky="ew",
    )

    ttk.Button(
        menu_frame,
        text="✦   CHYTRÝ GENERÁTOR TIKETŮ",
        command=show_smart_generator,
        style="Main.TButton",
    ).grid(
        row=0,
        column=1,
        padx=15,
        pady=12,
        sticky="ew",
    )

    ttk.Button(
        menu_frame,
        text="↗   TRENDY ČÍSEL",
        command=show_trends,
        style="Main.TButton",
    ).grid(
        row=1,
        column=0,
        padx=15,
        pady=12,
        sticky="ew",
    )

    ttk.Button(
        menu_frame,
        text="◕   GRAFY",
        command=show_graphs,
        style="Main.TButton",
    ).grid(
        row=1,
        column=1,
        padx=15,
        pady=12,
        sticky="ew",
    )

    ttk.Button(
        menu_frame,
        text="▼   FILTRY TIKETŮ",
        command=show_filters,
        style="Main.TButton",
    ).grid(
        row=2,
        column=0,
        padx=15,
        pady=12,
        sticky="ew",
    )

    ttk.Button(
        menu_frame,
        text="◷   POSLEDNÍ LOSOVÁNÍ",
        command=show_last_draws,
        style="Main.TButton",
    ).grid(
        row=2,
        column=1,
        padx=15,
        pady=12,
        sticky="ew",
    )

    ttk.Button(
        menu_frame,
        text="✓   DIAGNOSTIKA",
        command=show_diagnostics,
        style="Main.TButton",
    ).grid(
        row=3,
        column=0,
        padx=15,
        pady=12,
        sticky="ew",
    )

    ttk.Button(
        menu_frame,
        text="ⓘ   O PROGRAMU",
        command=show_about,
        style="Main.TButton",
    ).grid(
        row=3,
        column=1,
        padx=15,
        pady=12,
        sticky="ew",
    )

    ttk.Button(
        menu_frame,
        text="↻   AKTUALIZOVAT LOSOVÁNÍ",
        command=lambda: update_draws(
            root,
            database_info,
            status_label,
        ),
        style="Main.TButton",
    ).grid(
        row=4,
        column=0,
        columnspan=2,
        padx=15,
        pady=(18, 12),
        sticky="ew",
    )

    # --------------------------------------------------
    # UKONČENÍ
    # --------------------------------------------------

    ttk.Button(
        root,
        text="⏻   UKONČIT PROGRAM",
        command=root.destroy,
        width=25,
        style="Exit.TButton",
    ).pack(
        pady=(15, 10),
    )

    # --------------------------------------------------
    # STAVOVÝ ŘÁDEK
    # --------------------------------------------------

    status_frame = ttk.Frame(root)
    status_frame.pack(
        side="bottom",
        fill="x",
        padx=10,
        pady=8,
    )

    status_text = (
        f"Databáze: OK   |   "
        f"Losování: {info['draw_count']}   |   "
        f"Poslední: {info['last_draw_date']}"
    )

    status_label = ttk.Label(
        status_frame,
        text=status_text,
        style="Status.TLabel",
        anchor="w",
    )

    status_label.pack(fill="x")

    root.mainloop()


if __name__ == "__main__":
    create_main_window()