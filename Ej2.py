import tkinter as tk
from tkinter import messagebox, ttk
import math
import pygame
import random

# --- Clase Proyectil ---
class Proyectil:
    def __init__(self, x, y, rumbo, velocidad=15):
        self.x = x
        self.y = y
        self.rumbo = rumbo
        self.velocidad = velocidad
        self.distancia_max = 300  # máxima distancia que viaja

    def mover(self):
        rad = math.radians(self.rumbo)
        self.x += math.cos(rad) * self.velocidad
        self.y -= math.sin(rad) * self.velocidad
        self.distancia_max -= self.velocidad
        return self.distancia_max > 0

    def draw(self, canvas):
        canvas.create_oval(self.x-4, self.y-4, self.x+4, self.y+4, fill="#ffcc00", outline="#ff8800", width=2)

    def colisiona_con(self, barco):
        dist = math.sqrt((self.x - barco.posicionX)**2 + (self.y - barco.posicionY)**2)
        return dist < 30

# --- Clase Barco ---
class Barco:
    def __init__(self, nombre, velocidad, rumbo, numeroMunicion, posicionX, posicionY):
        self.nombre = nombre
        self.velocidad = velocidad
        self.rumbo = rumbo
        self.numeroMunicion = numeroMunicion
        self.posicionX = posicionX
        self.posicionY = posicionY
        self.salud = 100  # nueva propiedad
        self.ultimo_disparo = 0  # control de cadencia de fuego IA
        self.contador_cambio_rumbo = 0  # para IA cambio de rumbo

    def disparar(self):
        if self.numeroMunicion > 0:
            self.numeroMunicion -= 1
            print(f"{self.nombre} ha disparado. Munición restante: {self.numeroMunicion}")
            try:
                pygame.mixer.Sound("disparo.wav").play()
            except:
                pass
        else:
            print(f"{self.nombre} no tiene munición.")

    def recibir_impacto(self, danio=25):
        self.salud -= danio
        print(f"{self.nombre} ha recibido impacto. Salud: {self.salud}")

    def setVelocidad(self, nueva_velocidad):
        if 0 <= nueva_velocidad <= 20:
            self.velocidad = nueva_velocidad

    def setRumbo(self, nuevo_rumbo):
        if 1 <= nuevo_rumbo <= 359:
            self.rumbo = nuevo_rumbo

    def mover(self):
        rad = math.radians(self.rumbo)
        self.posicionX += math.cos(rad) * (self.velocidad / 5)
        self.posicionY -= math.sin(rad) * (self.velocidad / 5)

        # Mantiene los barcos dentro del área visible
        if self.posicionX < 0: self.posicionX = 1100
        if self.posicionX > 1100: self.posicionX = 0
        if self.posicionY < 0: self.posicionY = 650
        if self.posicionY > 650: self.posicionY = 0

    def ia_comportamiento(self, barcos_aliados):
        """IA: cambio de rumbo aleatorio, evasión, etc."""
        self.contador_cambio_rumbo += 1
        
        # Cambiar rumbo cada 30 ciclos
        if self.contador_cambio_rumbo > 30:
            nuevo_rumbo = self.rumbo + random.randint(-30, 30)
            self.setRumbo(max(1, min(359, nuevo_rumbo)))
            self.contador_cambio_rumbo = 0
        
        # Evitar colisiones con otros barcos
        for otro in barcos_aliados:
            if otro is self:
                continue
            dist = math.sqrt((self.posicionX - otro.posicionX)**2 + (self.posicionY - otro.posicionY)**2)
            if dist < 100:
                # Cambiar rumbo para evitar
                nuevo_rumbo = self.rumbo + 45
                self.setRumbo(max(1, min(359, nuevo_rumbo)))


    def draw(self, canvas, activo=False):
        """Dibuja una forma de barco orientada según el rumbo en el canvas.
        Se crea casco con sombreado, estela, sombra y bandera pirata."""
        # tamaño relativo
        size = 18 + (self.velocidad / 2)
        rad = math.radians(self.rumbo)

        # forma base (triángulo hacia arriba) centrada en (0,0)
        pts = [
            (0, -size),           # proa
            (-size * 0.6, size),  # popa izquierda
            (size * 0.6, size)    # popa derecha
        ]

        # rotar y trasladar
        rotated = []
        for x, y in pts:
            xr = x * math.cos(rad) - y * math.sin(rad)
            yr = x * math.sin(rad) + y * math.cos(rad)
            rotated.append((xr + self.posicionX, yr + self.posicionY))

        # sombra debajo (intento con stipple, con fallback)
        shadow_radius_x = size * 1.1
        shadow_radius_y = size * 0.4
        try:
            canvas.create_oval(self.posicionX - shadow_radius_x, self.posicionY + size*0.6 - shadow_radius_y,
                               self.posicionX + shadow_radius_x, self.posicionY + size*0.6 + shadow_radius_y,
                               fill="#021a24", outline="", stipple="gray12")
        except Exception:
            canvas.create_oval(self.posicionX - shadow_radius_x, self.posicionY + size*0.6 - shadow_radius_y,
                               self.posicionX + shadow_radius_x, self.posicionY + size*0.6 + shadow_radius_y,
                               fill="#021a24", outline="")

        # casco en 2 capas para dar profundidad
        hull_dark = []
        hull_light = []
        for x, y in pts:
            xr = x * math.cos(rad) - y * math.sin(rad)
            yr = x * math.sin(rad) + y * math.cos(rad)
            hull_dark.append((xr + self.posicionX, yr + self.posicionY + 2))
            hull_light.append((xr + self.posicionX, yr + self.posicionY))

        canvas.create_polygon(hull_dark, fill="#3f2418", outline="#1b0f0a")
        canvas.create_polygon(hull_light, fill="#8b5a3c", outline="#3a1f14")

        # estela / wake: trazos curvos hacia atrás del barco
        wake_color = "#063a4f"
        for i in range(1, 6):
            back_dist = size * (0.8 + i*0.6)
            bx = self.posicionX - math.cos(rad) * back_dist
            by = self.posicionY + math.sin(rad) * back_dist
            sw = max(1, int(size * (0.6 - i*0.08)))
            canvas.create_oval(bx - sw*2, by - sw/2, bx + sw*2, by + sw/2, outline=wake_color)

        # mástil y bandera
        mast_length = size * 1.1
        mx = self.posicionX + math.cos(rad) * (-mast_length * 0.15)
        my = self.posicionY - math.sin(rad) * (-mast_length * 0.15)
        mx2 = mx + math.cos(rad) * mast_length
        my2 = my - math.sin(rad) * mast_length
        canvas.create_line(mx, my, mx2, my2, fill="#2b1b12", width=2)

        # bandera triangular (negra con borde claro)
        flag_w = mast_length * 0.6
        fx1 = mx2
        fy1 = my2
        fx2 = fx1 + math.cos(rad + math.pi/2) * (flag_w * 0.4)
        fy2 = fy1 - math.sin(rad + math.pi/2) * (flag_w * 0.4)
        fx3 = fx1 + math.cos(rad) * (flag_w * 0.9)
        fy3 = fy1 - math.sin(rad) * (flag_w * 0.9)
        canvas.create_polygon([fx1, fy1, fx2, fy2, fx3, fy3], fill="#000", outline="#eee")

        # detalle simple (pequeño círculo blanco en la bandera)
        cx = fx1 + (fx3-fx1)*0.45
        cy = fy1 + (fy3-fy1)*0.45
        canvas.create_oval(cx-3, cy-3, cx+3, cy+3, fill="#fff", outline="")


# --- Clase Interfaz ---
class Interfaz:
    def __init__(self, root):
        self.root = root
        self.root.title("🌊 Simulador de Barcos 🌊")
        self.root.geometry("1500x800")
        self.root.configure(bg="#1a3a4a")

        # Inicializar pygame (opcional)
        try:
            pygame.mixer.init()
            pygame.mixer.music.load("fondo.mp3")
            pygame.mixer.music.play(-1)
        except:
            print("No se pudo cargar el sonido. (opcional)")

        # Ya no cargamos imágenes: usamos dibujo vectorial en canvas (estética pirata)
        self.fondo_img = None
        self.barco_img = None

        # --- Lienzo principal ---
        # Lienzo principal: mar oscuro con estética de guerra pirata
        self.canvas = tk.Canvas(self.root, width=1100, height=650, highlightthickness=0)
        self.canvas.pack(side="left", padx=15, pady=15)

        # --- Panel lateral ---
        # Panel lateral con estética pirata (tonos pergamino y madera)
        panel = tk.Frame(root, bg="#2d1810", relief="sunken", bd=3)
        panel.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        # Crear un Canvas con scrollbar para el panel lateral
        canvas_panel = tk.Canvas(panel, bg="#2d1810", highlightthickness=0, relief="flat")
        scrollbar = tk.Scrollbar(panel, orient="vertical", command=canvas_panel.yview)
        scrollable_frame = tk.Frame(canvas_panel, bg="#2d1810")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas_panel.configure(scrollregion=canvas_panel.bbox("all"))
        )
        
        canvas_panel.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas_panel.configure(yscrollcommand=scrollbar.set)
        
        # Bindings para scroll con rueda del ratón
        def _on_mousewheel(event):
            canvas_panel.yview_scroll(int(-1*(event.delta/120)), "units")
        
        def _on_mousewheel_linux(event):
            # Para Linux
            if event.num == 5:
                canvas_panel.yview_scroll(3, "units")
            elif event.num == 4:
                canvas_panel.yview_scroll(-3, "units")
        
        canvas_panel.bind_all("<MouseWheel>", _on_mousewheel)
        canvas_panel.bind_all("<Button-4>", _on_mousewheel_linux)
        canvas_panel.bind_all("<Button-5>", _on_mousewheel_linux)
        scrollable_frame.bind_all("<MouseWheel>", _on_mousewheel)
        scrollable_frame.bind_all("<Button-4>", _on_mousewheel_linux)
        scrollable_frame.bind_all("<Button-5>", _on_mousewheel_linux)
        
        canvas_panel.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Usar scrollable_frame como si fuera el panel
        panel = scrollable_frame

        # Título con efecto de madera
        title_label = tk.Label(panel, text="⚓ Cuartel de la Flota ⚓", bg="#3d2817",
                 font=("Old English Text MT", 16, "bold"), fg="#d4a574")
        title_label.pack(pady=12, padx=6, fill="x", expand=False)
        title_label.config(relief="raised", bd=2)

        # Separador
        sep1 = tk.Frame(panel, bg="#5a4a3a", height=2)
        sep1.pack(fill="x", padx=4, pady=4)

        # Label para lista de barcos
        tk.Label(panel, text="📜 Flota Activa", bg="#2d1810", fg="#d4a574", 
                font=("Arial", 10, "bold")).pack(pady=6)

        self.lista_barcos = tk.Listbox(panel, width=28, font=("Courier", 10), relief="sunken", bd=2,
                                       bg="#0f0f0f", fg="#c9a86f", selectmode="single")
        self.lista_barcos.pack(pady=4, padx=8, fill="both", expand=True)
        
        # Bindings para navegación con flechas arriba/abajo
        self.lista_barcos.bind("<Up>", self._navegar_lista_arriba)
        self.lista_barcos.bind("<Down>", self._navegar_lista_abajo)

        # Separador
        sep2 = tk.Frame(panel, bg="#5a4a3a", height=2)
        sep2.pack(fill="x", padx=4, pady=6)

        # --- Controles (barras + botones +/-) ---
        ctrl_frame = tk.Frame(panel, bg="#2d1810")
        ctrl_frame.pack(pady=8, padx=4, fill="both", expand=False)

        # Velocidad
        tk.Label(ctrl_frame, text="⚓ Velocidad", bg="#3d2817", fg="#d4a574", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", columnspan=3, padx=4, pady=4)
        self.speed_bar = ttk.Progressbar(ctrl_frame, orient="horizontal", length=160, mode="determinate", maximum=20)
        self.speed_bar.grid(row=1, column=0, columnspan=2, padx=4, pady=2, sticky="ew")
        self.lbl_speed_val = tk.Label(ctrl_frame, text="0", bg="#2d1810", fg="#d4a574", font=("Arial", 10, "bold"))
        self.lbl_speed_val.grid(row=1, column=2, padx=6)

        sp_btns = tk.Frame(ctrl_frame, bg="#2d1810")
        sp_btns.grid(row=2, column=0, columnspan=3, pady=4, padx=4)
        tk.Button(sp_btns, text="−", command=lambda: self.adjust_speed(-1), width=3, bg="#5a3a2f", fg="#d4a574", font=("Arial", 9, "bold")).pack(side="left", padx=6)
        tk.Button(sp_btns, text="+", command=lambda: self.adjust_speed(1), width=3, bg="#5a3a2f", fg="#d4a574", font=("Arial", 9, "bold")).pack(side="left", padx=6)

        # Munición
        tk.Label(ctrl_frame, text="🔫 Munición", bg="#3d2817", fg="#d4a574", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky="w", columnspan=3, padx=4, pady=4)
        self.mun_bar = ttk.Progressbar(ctrl_frame, orient="horizontal", length=160, mode="determinate", maximum=20)
        self.mun_bar.grid(row=4, column=0, columnspan=2, padx=4, pady=2, sticky="ew")
        self.lbl_mun_val = tk.Label(ctrl_frame, text="0", bg="#2d1810", fg="#d4a574", font=("Arial", 10, "bold"))
        self.lbl_mun_val.grid(row=4, column=2, padx=6)

        mun_btns = tk.Frame(ctrl_frame, bg="#2d1810")
        mun_btns.grid(row=5, column=0, columnspan=3, pady=4, padx=4)
        tk.Button(mun_btns, text="−", command=lambda: self.adjust_mun(-1), width=3, bg="#5a3a2f", fg="#d4a574", font=("Arial", 9, "bold")).pack(side="left", padx=6)
        tk.Button(mun_btns, text="+", command=lambda: self.adjust_mun(1), width=3, bg="#5a3a2f", fg="#d4a574", font=("Arial", 9, "bold")).pack(side="left", padx=6)

        # Rumbo
        tk.Label(ctrl_frame, text="🧭 Rumbo (°)", bg="#3d2817", fg="#d4a574", font=("Arial", 10, "bold")).grid(row=6, column=0, sticky="w", columnspan=3, padx=4, pady=4)
        self.rumbo_bar = ttk.Progressbar(ctrl_frame, orient="horizontal", length=160, mode="determinate", maximum=359)
        self.rumbo_bar.grid(row=7, column=0, columnspan=2, padx=4, pady=2, sticky="ew")
        self.lbl_rumbo_val = tk.Label(ctrl_frame, text="0", bg="#2d1810", fg="#d4a574", font=("Arial", 10, "bold"))
        self.lbl_rumbo_val.grid(row=7, column=2, padx=6)

        rumbo_btns = tk.Frame(ctrl_frame, bg="#2d1810")
        rumbo_btns.grid(row=8, column=0, columnspan=3, pady=4, padx=4)
        tk.Button(rumbo_btns, text="−", command=lambda: self.adjust_rumbo(-10), width=3, bg="#5a3a2f", fg="#d4a574", font=("Arial", 9, "bold")).pack(side="left", padx=6)
        tk.Button(rumbo_btns, text="+", command=lambda: self.adjust_rumbo(10), width=3, bg="#5a3a2f", fg="#d4a574", font=("Arial", 9, "bold")).pack(side="left", padx=6)

        # Separador
        sep3 = tk.Frame(panel, bg="#5a4a3a", height=2)
        sep3.pack(fill="x", padx=4, pady=6)

        # --- Botones redondeados estilo pirata ---
        def crear_boton_redondeado(parent, texto, comando, bg="#5b2e1e", fg="#f7e7cf"):
            w, h = 200, 38
            c = tk.Canvas(parent, width=w, height=h, bg=parent['bg'], highlightthickness=0)
            radius = 18
            x0, y0, x1, y1 = 2, 2, w-2, h-2
            # sombras y relleno
            fill = bg
            border = "#2a1a14"
            c.create_oval(x0, y0, x0+2*radius, y0+2*radius, fill=fill, outline=border)
            c.create_oval(x1-2*radius, y0, x1, y0+2*radius, fill=fill, outline=border)
            c.create_oval(x0, y1-2*radius, x0+2*radius, y1, fill=fill, outline=border)
            c.create_oval(x1-2*radius, y1-2*radius, x1, y1, fill=fill, outline=border)
            c.create_rectangle(x0+radius, y0, x1-radius, y1, fill=fill, outline=border)
            c.create_rectangle(x0, y0+radius, x1, y1-radius, fill=fill, outline=border)
            text_id = c.create_text(w/2, h/2, text=texto, fill=fg, font=("Arial", 10, "bold"))
            c.pack(pady=6)
            c.config(cursor="hand2")

            def on_click(e):
                comando()

            def on_enter(e):
                c.itemconfigure(text_id, fill="#fff")

            def on_leave(e):
                c.itemconfigure(text_id, fill=fg)

            c.bind("<Button-1>", on_click)
            c.bind("<Enter>", on_enter)
            c.bind("<Leave>", on_leave)
            return c

        crear_boton_redondeado(panel, "➕ Crear Barco", self.crear_barco, bg="#7b3f2f")
        crear_boton_redondeado(panel, "🎯 Seleccionar Barco", self.seleccionar_barco, bg="#6b2f2f")
        crear_boton_redondeado(panel, "💥 Disparar", self.disparar, bg="#3f1f1f")
        crear_boton_redondeado(panel, "🏥 Curar Barco", self.curar_barco, bg="#1f5f3f")

        # --- Lista de barcos ---
        self.barcos = []
        self.barco_activo = None
        self.proyectiles = []  # lista para almacenar proyectiles activos
        self.crear_barcos_iniciales()

        # --- Iniciar animación ---
        self.actualizar_pantalla()

    def crear_barcos_iniciales(self):
        iniciales = [
            ("La Inmaculada", 10, 90, 5, 100, 100),
            ("Santa Catalina", 5, 180, 3, 300, 200),
            ("Santa María", 8, 270, 4, 400, 300)
        ]
        for datos in iniciales:
            b = Barco(*datos)
            self.barcos.append(b)
            self.lista_barcos.insert(tk.END, b.nombre)

    def crear_barco(self):
        # Ventana Toplevel para crear un barco con propiedades - Estilo Pirata
        win = tk.Toplevel(self.root)
        win.title("⚓ Crear Nuevo Barco")
        win.geometry("420x600")
        win.transient(self.root)
        win.grab_set()
        win.configure(bg="#001f2f")
        
        # Título elegante
        title_frame = tk.Frame(win, bg="#003d5a", height=50)
        title_frame.pack(fill="x", padx=0, pady=0)
        title_label = tk.Label(title_frame, text="⚓ NUEVA NAVE PIRATA ⚓", 
                               bg="#003d5a", fg="#d4a574", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)
        
        # Canvas con scroll para el contenido
        canvas_scroll = tk.Canvas(win, bg="#001f2f", highlightthickness=0, relief="flat", height=500)
        scrollbar = tk.Scrollbar(win, orient="vertical", command=canvas_scroll.yview)
        main_frame = tk.Frame(canvas_scroll, bg="#001f2f")
        
        main_frame.bind(
            "<Configure>",
            lambda e: canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all"))
        )
        
        canvas_window = canvas_scroll.create_window((0, 0), window=main_frame, anchor="nw")
        canvas_scroll.configure(yscrollcommand=scrollbar.set)
        
        # Bindings para scroll con rueda del ratón - MEJORADO
        def _on_mousewheel(event):
            canvas_scroll.yview_scroll(int(-1*(event.delta/120)), "units")
            return "break"
        
        def _on_mousewheel_linux(event):
            if event.num == 5:
                canvas_scroll.yview_scroll(3, "units")
            elif event.num == 4:
                canvas_scroll.yview_scroll(-3, "units")
            return "break"
        
        # Vincular eventos a los widgets relevantes
        win.bind("<MouseWheel>", _on_mousewheel)
        win.bind("<Button-4>", _on_mousewheel_linux)
        win.bind("<Button-5>", _on_mousewheel_linux)
        canvas_scroll.bind("<MouseWheel>", _on_mousewheel)
        canvas_scroll.bind("<Button-4>", _on_mousewheel_linux)
        canvas_scroll.bind("<Button-5>", _on_mousewheel_linux)
        main_frame.bind("<MouseWheel>", _on_mousewheel)
        main_frame.bind("<Button-4>", _on_mousewheel_linux)
        main_frame.bind("<Button-5>", _on_mousewheel_linux)
        
        canvas_scroll.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Helper para crear campos
        def crear_campo(parent, label_text, icono=""):
            frame = tk.Frame(parent, bg="#001f2f")
            frame.pack(pady=8, fill="x", padx=12)
            lbl = tk.Label(frame, text=f"{icono} {label_text}", bg="#001f2f", 
                          fg="#d4a574", font=("Arial", 10, "bold"))
            lbl.pack(anchor="w", padx=4)
            entry = tk.Entry(frame, bg="#0f3f5f", fg="#c9a86f", font=("Courier", 10),
                            relief="sunken", bd=2, insertbackground="#d4a574")
            entry.pack(fill="x", padx=4, pady=4)
            # Vincular scroll con la rueda del ratón también al entry
            entry.bind("<MouseWheel>", _on_mousewheel)
            entry.bind("<Button-4>", _on_mousewheel_linux)
            entry.bind("<Button-5>", _on_mousewheel_linux)
            return entry

        nombre_e = crear_campo(main_frame, "Nombre del Barco", "🚢")
        velocidad_e = crear_campo(main_frame, "Velocidad (0-20)", "⚡")
        rumbo_e = crear_campo(main_frame, "Rumbo (1-359°)", "🧭")
        municion_e = crear_campo(main_frame, "Munición", "💣")
        x_e = crear_campo(main_frame, "Posición X (0-1100)", "↔️")
        y_e = crear_campo(main_frame, "Posición Y (0-650)", "↕️")
        
        # Valores por defecto
        nombre_e.insert(0, "Barco Pirata")
        velocidad_e.insert(0, "10")
        rumbo_e.insert(0, "90")
        municion_e.insert(0, "10")
        x_e.insert(0, "550")
        y_e.insert(0, "325")

        def confirmar():
            nombre = nombre_e.get().strip()
            if not nombre:
                messagebox.showwarning("⚠️ Atención", "Introduce un nombre para tu barco.")
                return
            try:
                velocidad = int(velocidad_e.get())
                rumbo = int(rumbo_e.get())
                municion = int(municion_e.get())
                x = int(x_e.get())
                y = int(y_e.get())
            except:
                messagebox.showwarning("⚠️ Atención", "Introduce valores numéricos válidos.")
                return
            velocidad = max(0, min(20, velocidad))
            rumbo = max(1, min(359, rumbo))
            x = max(0, min(1100, x))
            y = max(0, min(650, y))
            nuevo = Barco(nombre, velocidad, rumbo, municion, x, y)
            self.barcos.append(nuevo)
            self.lista_barcos.insert(tk.END, nuevo.nombre)
            # seleccionar automáticamente el barco creado
            self.barco_activo = nuevo
            self.update_controls()
            win.destroy()
            messagebox.showinfo("⚓ Barco Creado", f"¡'{nombre}' ha zarpado hacia la batalla!")

        # Frame de botones - DENTRO del canvas scrolleable
        btn_frame = tk.Frame(main_frame, bg="#001f2f")
        btn_frame.pack(pady=16, fill="x", padx=12)
        
        def crear_boton_redondeado_modal(parent, texto, comando, bg, fg="#fff"):
            """Crea un botón redondeado para el modal"""
            c = tk.Canvas(parent, width=170, height=42, bg="#001f2f", highlightthickness=0)
            c.pack(side="left", padx=6, expand=True, fill="both")
            
            def on_click(event):
                comando()
            
            def on_enter(event):
                c.itemconfig("bg_rect", fill="#" + bg.lstrip("#")[0:6])
                c.itemconfig("text_item", fill="#ffeb99")
            
            def on_leave(event):
                c.itemconfig("bg_rect", fill=bg)
                c.itemconfig("text_item", fill=fg)
            
            rect_id = c.create_rectangle(5, 5, 165, 37, fill=bg, outline="#5a4a3a", width=2, tags="bg_rect")
            text_id = c.create_text(85, 21, text=texto, font=("Arial", 10, "bold"), fill=fg, tags="text_item")
            c.bind("<Button-1>", on_click)
            c.bind("<Enter>", on_enter)
            c.bind("<Leave>", on_leave)
            # Vincular scroll también al botón
            c.bind("<MouseWheel>", _on_mousewheel)
            c.bind("<Button-4>", _on_mousewheel_linux)
            c.bind("<Button-5>", _on_mousewheel_linux)
        
        crear_boton_redondeado_modal(btn_frame, "✓ Crear", confirmar, bg="#1f5f3f")
        crear_boton_redondeado_modal(btn_frame, "✕ Cerrar", win.destroy, bg="#5f1f1f")

    def seleccionar_barco(self):
        seleccion = self.lista_barcos.curselection()
        if not seleccion:
            messagebox.showwarning("Atención", "Selecciona un barco primero.")
            return
        self.barco_activo = self.barcos[seleccion[0]]
        messagebox.showinfo("Barco activo", f"Ahora controlas: {self.barco_activo.nombre}")
        self.update_controls()

    def _navegar_lista_arriba(self, event=None):
        """Navega hacia arriba en la lista de barcos"""
        seleccion = self.lista_barcos.curselection()
        if not seleccion:
            # Si no hay selección, selecciona el último barco
            if self.barcos:
                self.lista_barcos.selection_set(len(self.barcos) - 1)
                self.lista_barcos.see(len(self.barcos) - 1)
                self.barco_activo = self.barcos[len(self.barcos) - 1]
                self.update_controls()
        else:
            idx = seleccion[0]
            if idx > 0:
                nuevo_idx = idx - 1
                self.lista_barcos.selection_clear(0, tk.END)
                self.lista_barcos.selection_set(nuevo_idx)
                self.lista_barcos.see(nuevo_idx)
                self.barco_activo = self.barcos[nuevo_idx]
                self.update_controls()
        return "break"  # Prevenir el comportamiento por defecto

    def _navegar_lista_abajo(self, event=None):
        """Navega hacia abajo en la lista de barcos"""
        seleccion = self.lista_barcos.curselection()
        if not seleccion:
            # Si no hay selección, selecciona el primer barco
            if self.barcos:
                self.lista_barcos.selection_set(0)
                self.lista_barcos.see(0)
                self.barco_activo = self.barcos[0]
                self.update_controls()
        else:
            idx = seleccion[0]
            if idx < len(self.barcos) - 1:
                nuevo_idx = idx + 1
                self.lista_barcos.selection_clear(0, tk.END)
                self.lista_barcos.selection_set(nuevo_idx)
                self.lista_barcos.see(nuevo_idx)
                self.barco_activo = self.barcos[nuevo_idx]
                self.update_controls()
        return "break"  # Prevenir el comportamiento por defecto

    def aumentar_velocidad(self):
        if not self.barco_activo:
            return
        nueva = self.barco_activo.velocidad + 2
        self.barco_activo.setVelocidad(min(nueva, 20))
        self.update_controls()

    # Controles conectados a las barras
    def update_controls(self):
        if not hasattr(self, 'speed_bar'):
            return
        if not self.barco_activo:
            self.speed_bar['value'] = 0
            self.mun_bar['value'] = 0
            self.rumbo_bar['value'] = 0
            self.lbl_speed_val.config(text="0")
            self.lbl_mun_val.config(text="0")
            self.lbl_rumbo_val.config(text="0")
            return
        self.speed_bar['value'] = self.barco_activo.velocidad
        self.mun_bar['value'] = self.barco_activo.numeroMunicion
        self.rumbo_bar['value'] = self.barco_activo.rumbo
        self.lbl_speed_val.config(text=str(self.barco_activo.velocidad))
        self.lbl_mun_val.config(text=str(self.barco_activo.numeroMunicion))
        self.lbl_rumbo_val.config(text=str(self.barco_activo.rumbo))

    def adjust_speed(self, delta):
        if not self.barco_activo:
            return
        nueva = self.barco_activo.velocidad + delta
        self.barco_activo.setVelocidad(max(0, min(20, nueva)))
        self.update_controls()

    def adjust_mun(self, delta):
        if not self.barco_activo:
            return
        nueva = self.barco_activo.numeroMunicion + delta
        self.barco_activo.numeroMunicion = max(0, nueva)
        self.update_controls()

    def adjust_rumbo(self, delta):
        if not self.barco_activo:
            return
        nueva = self.barco_activo.rumbo + delta
        # Mantener rumbo dentro del rango (1-359)
        nueva = nueva % 360
        if nueva == 0:
            nueva = 360
        self.barco_activo.setRumbo(nueva)
        self.update_controls()

    def cambiar_rumbo(self):
        if not self.barco_activo:
            return
        # Ventana pequeña para cambiar rumbo
        win = tk.Toplevel(self.root)
        win.title("Cambiar Rumbo")
        win.geometry("260x120")
        win.transient(self.root)
        win.grab_set()
        tk.Label(win, text="Nuevo rumbo (1-359):").pack(pady=6)
        entry = tk.Entry(win)
        entry.pack(pady=4)

        def aplicar():
            try:
                val = int(entry.get())
            except:
                return
            if 1 <= val <= 359:
                self.barco_activo.setRumbo(val)
            win.destroy()

        tk.Button(win, text="Aplicar", command=aplicar, bg="#5b3f2f", fg="#fff").pack(pady=6)

    def disparar(self):
        if not self.barco_activo:
            return
        self.barco_activo.disparar()
        # Crear proyectil desde la proa del barco
        if self.barco_activo.numeroMunicion < self.barco_activo.numeroMunicion + 1:  # ya gastó munición en disparar()
            size = 18 + (self.barco_activo.velocidad / 2)
            rad = math.radians(self.barco_activo.rumbo)
            # Proyectil sale de la proa
            px = self.barco_activo.posicionX + math.cos(rad) * size
            py = self.barco_activo.posicionY - math.sin(rad) * size
            proyectil = Proyectil(px, py, self.barco_activo.rumbo)
            self.proyectiles.append(proyectil)
        self.update_controls()

    def curar_barco(self):
        if not self.barco_activo:
            messagebox.showwarning("Advertencia", "Debes seleccionar un barco primero")
            return
        cantidad_curacion = 25
        salud_anterior = self.barco_activo.salud
        self.barco_activo.salud = min(100, self.barco_activo.salud + cantidad_curacion)
        cantidad_real = self.barco_activo.salud - salud_anterior
        messagebox.showinfo("Curación", f"{self.barco_activo.nombre} ha sido curado +{cantidad_real} HP\nSalud: {self.barco_activo.salud}/100")
        self.update_controls()

    def actualizar_pantalla(self):
        self.canvas.delete("all")

        # Fondo: mar oscuro
        sea_color = "#001f2f"
        self.canvas.configure(bg=sea_color)
        w = 1100; h = 650
        
        # Olas más elaboradas y animadas
        for i in range(15):
            y = 50 + i*45
            for x in range(-100, w+100, 70):
                # Olas principales (más azules)
                self.canvas.create_arc(x, y-15, x+70, y+15, 
                                      start=0, extent=180, style="arc", outline="#003d5a", width=2)
                # Olas secundarias (más claras y sutiles)
                self.canvas.create_arc(x+35, y+10, x+70+35, y+30, 
                                      start=0, extent=180, style="arc", outline="#00546b", width=1)
        
        # Luz de luna / luz marina
        self.canvas.create_oval(w-120, -50, w+50, 80, fill="#1a4a5a", outline="")

        # IA de barcos: comportamiento y disparo
        for barco in self.barcos[:]:  # copia para permitir eliminación
            if barco.salud <= 0:
                self.barcos.remove(barco)
                self.lista_barcos.delete(0, tk.END)
                for b in self.barcos:
                    self.lista_barcos.insert(tk.END, b.nombre)
                if barco == self.barco_activo:
                    self.barco_activo = None
                continue
            
            barco.ia_comportamiento(self.barcos)
            
            # IA dispara ocasionalmente a otros barcos
            barco.ultimo_disparo += 1
            if barco.ultimo_disparo > 40 and barco.numeroMunicion > 0 and random.random() < 0.3:
                barco.disparar()
                barco.ultimo_disparo = 0
                # Crear proyectil
                size = 18 + (barco.velocidad / 2)
                rad = math.radians(barco.rumbo)
                px = barco.posicionX + math.cos(rad) * size
                py = barco.posicionY - math.sin(rad) * size
                proyectil = Proyectil(px, py, barco.rumbo)
                self.proyectiles.append(proyectil)

        # Actualizar y dibujar proyectiles
        for proyectil in self.proyectiles[:]:
            if not proyectil.mover():
                self.proyectiles.remove(proyectil)
                continue
            
            # Detectar colisiones con barcos
            for barco in self.barcos:
                if proyectil.colisiona_con(barco):
                    barco.recibir_impacto(25)
                    self.proyectiles.remove(proyectil)
                    break
            else:
                proyectil.draw(self.canvas)

        # Detectar colisiones entre barcos
        for i, barco1 in enumerate(self.barcos):
            for barco2 in self.barcos[i+1:]:
                dist = math.sqrt((barco1.posicionX - barco2.posicionX)**2 + (barco1.posicionY - barco2.posicionY)**2)
                if dist < 50:  # Colisión si están muy cerca
                    # Aplicar daño a ambos barcos (5 HP por contacto)
                    barco1.recibir_impacto(5)
                    barco2.recibir_impacto(5)

        # Dibujar barcos con forma
        for barco in self.barcos:
            barco.mover()
            activo = (barco == self.barco_activo)
            barco.draw(self.canvas, activo=activo)
            color = "#ffebcd" if barco == self.barco_activo else "#f7efe0"
            self.canvas.create_text(barco.posicionX, barco.posicionY - 26,
                                    text=barco.nombre, fill=color, font=("Courier", 9, "bold"))
            
            # Dibujar barra de salud sobre el barco
            salud_percent = barco.salud / 100
            barra_x1 = barco.posicionX - 20
            barra_y1 = barco.posicionY - 45
            barra_x2 = barco.posicionX + 20
            barra_y2 = barco.posicionY - 40
            # Fondo rojo
            self.canvas.create_rectangle(barra_x1, barra_y1, barra_x2, barra_y2, fill="#330000", outline="#990000")
            # Relleno verde/rojo según salud
            color_salud = "#00ff00" if salud_percent > 0.5 else "#ffaa00" if salud_percent > 0.2 else "#ff0000"
            self.canvas.create_rectangle(barra_x1, barra_y1, barra_x1 + (barra_x2 - barra_x1) * salud_percent, 
                                        barra_y2, fill=color_salud, outline="")

        self.root.after(100, self.actualizar_pantalla)


# --- Programa principal ---
if __name__ == "__main__":
    root = tk.Tk()
    app = Interfaz(root)
    root.mainloop()
