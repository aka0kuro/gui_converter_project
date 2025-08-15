#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Interfaz Gráfica para el Convertidor Multi-Formato a EPUB
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import sys
from pathlib import Path
import subprocess
import queue
import time

# Importar el convertidor principal
try:
    from doc_to_epub import MultiFormatToEpubConverter
    CONVERTER_AVAILABLE = True
except ImportError:
    CONVERTER_AVAILABLE = False
    print("Convertidor principal no disponible, usando funcionalidad básica")

class EpubConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Convertidor Multi-Formato a EPUB")
        self.root.geometry("750x600")
        self.root.minsize(600, 400)
        
        # Variables
        self.input_files = []
        self.output_directory = tk.StringVar(value="./epub_output")
        self.title_var = tk.StringVar()
        self.author_var = tk.StringVar()
        self.conversion_queue = queue.Queue()
        self.is_converting = False
        
        # Crear interfaz
        self.create_widgets()
        
        # Inicializar convertidor
        self.converter = None
        if CONVERTER_AVAILABLE:
            try:
                self.converter = MultiFormatToEpubConverter()
                self.add_log_message("✅ Convertidor inicializado correctamente")
            except Exception as e:
                self.add_log_message(f"❌ Error al inicializar convertidor: {e}")
                self.converter = None
        else:
            self.add_log_message("⚠️ Convertidor no disponible - modo básico")
        
        # Mensaje de bienvenida
        self.add_log_message("🚀 Interfaz gráfica iniciada correctamente")
        self.add_log_message("📋 Registro de actividad listo - todas las operaciones serán registradas aquí")
    
    def create_widgets(self):
        """Crear todos los widgets de la interfaz"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="5")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Título principal
        title_label = ttk.Label(main_frame, text="Convertidor Multi-Formato a EPUB", 
                               font=('TkDefaultFont', 14, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        # Sección de archivos de entrada
        self.create_input_section(main_frame)
        
        # Sección de configuración
        self.create_config_section(main_frame)
        
        # Sección de conversión
        self.create_conversion_section(main_frame)
        
        # Sección de log
        self.create_log_section(main_frame)
        
        # Barra de estado
        self.create_status_bar(main_frame)
    
    def create_input_section(self, parent):
        """Crear sección de entrada de archivos"""
        # Frame principal
        input_frame = ttk.LabelFrame(parent, text="📁 Archivos de Entrada", padding="5")
        input_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=(5, 3))
        input_frame.columnconfigure(1, weight=1)
        
        # Botones de selección
        ttk.Button(input_frame, text="📄 Seleccionar Archivos", 
                  command=self.select_input_files).grid(row=0, column=0, padx=(0, 5), pady=3)
        
        ttk.Button(input_frame, text="📁 Seleccionar Directorio", 
                  command=self.select_input_directory).grid(row=0, column=1, padx=(0, 5), pady=3)
        
        ttk.Button(input_frame, text="🗑️ Limpiar Lista", 
                  command=self.clear_input_files).grid(row=0, column=2, pady=3)
        
        # Información de archivos soportados
        info_text = "Formatos soportados: DOC, DOCX, TXT, HTML, RTF, CHM, MD"
        ttk.Label(input_frame, text=info_text, font=('TkDefaultFont', 8), 
                 foreground='blue').grid(row=1, column=0, columnspan=3, pady=(3, 0))
        
        # Información de navegación
        nav_text = "💡 Consejo: Usa 'Seleccionar Archivos' para navegar por discos y carpetas del sistema"
        ttk.Label(input_frame, text=nav_text, font=('TkDefaultFont', 7), 
                 foreground='green').grid(row=2, column=0, columnspan=3, pady=(3, 0))
        
        # Lista de archivos
        list_frame = ttk.Frame(input_frame)
        list_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 0))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Scrollbar para la lista
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Listbox con scrollbar
        self.main_files_listbox = tk.Listbox(list_frame, height=4, yscrollcommand=scrollbar.set)
        self.main_files_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.config(command=self.main_files_listbox.yview)
        
        # Etiqueta de información
        self.files_info_label = ttk.Label(input_frame, text="0 archivos seleccionados", 
                                        font=('TkDefaultFont', 8))
        self.files_info_label.grid(row=4, column=0, columnspan=3, pady=(3, 0))
    
    def create_config_section(self, parent):
        """Crear sección de configuración"""
        # Frame para configuración
        config_frame = ttk.LabelFrame(parent, text="Configuración", padding="5")
        config_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 5))
        config_frame.columnconfigure(1, weight=1)
        
        # Título
        ttk.Label(config_frame, text="Título:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        ttk.Entry(config_frame, textvariable=self.title_var, width=35).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        # Autor
        ttk.Label(config_frame, text="Autor:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5))
        ttk.Entry(config_frame, textvariable=self.author_var, width=35).grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        # Directorio de salida
        ttk.Label(config_frame, text="Directorio de salida:").grid(row=2, column=0, sticky=tk.W, padx=(0, 5))
        ttk.Entry(config_frame, textvariable=self.output_directory, width=35).grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(config_frame, text="...", width=3, 
                  command=self.select_output_directory).grid(row=2, column=2)
    
    def create_conversion_section(self, parent):
        """Crear sección de conversión"""
        # Frame para conversión
        conversion_frame = ttk.LabelFrame(parent, text="Conversión", padding="5")
        conversion_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Botones de conversión
        button_frame = ttk.Frame(conversion_frame)
        button_frame.grid(row=0, column=0, columnspan=3)
        
        self.convert_button = ttk.Button(button_frame, text="Convertir Archivos", 
                                        command=self.start_conversion)
        self.convert_button.grid(row=0, column=0, padx=(0, 5))
        
        self.stop_button = ttk.Button(button_frame, text="Detener", 
                                     command=self.stop_conversion, state=tk.DISABLED)
        self.stop_button.grid(row=0, column=1, padx=(0, 5))
        
        ttk.Button(button_frame, text="Abrir Directorio de Salida", 
                  command=self.open_output_directory).grid(row=0, column=2)
        
        # Barra de progreso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(conversion_frame, variable=self.progress_var, 
                                           maximum=100, mode='determinate')
        self.progress_bar.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # Etiqueta de progreso
        self.progress_label = ttk.Label(conversion_frame, text="Listo para convertir")
        self.progress_label.grid(row=2, column=0, columnspan=3, pady=(3, 0))
    
    def create_log_section(self, parent):
        """Crear sección de log"""
        # Frame para log
        log_frame = ttk.LabelFrame(parent, text="Registro de Actividad", padding="5")
        log_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 5))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # Área de texto para el log (más compacta)
        self.log_text = scrolledtext.ScrolledText(
            log_frame, 
            height=10,  # Altura reducida para interfaz más compacta
            wrap=tk.WORD,
            font=('Consolas', 8),  # Fuente más pequeña
            bg='#f8f9fa',  # Fondo ligeramente coloreado
            fg='#212529'   # Color de texto oscuro
        )
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Botones para el log
        log_buttons_frame = ttk.Frame(log_frame)
        log_buttons_frame.grid(row=1, column=0, pady=(3, 0))
        
        ttk.Button(log_buttons_frame, text="🗑️ Limpiar Log", 
                  command=self.clear_log).grid(row=0, column=0, padx=(0, 5))
        
        ttk.Button(log_buttons_frame, text="💾 Guardar Log", 
                  command=self.save_log).grid(row=0, column=1, padx=(0, 5))
        
        ttk.Button(log_buttons_frame, text="📊 Copiar Log", 
                  command=self.copy_log).grid(row=0, column=2, padx=(0, 5))
        
        ttk.Button(log_buttons_frame, text="🔍 Buscar en Log", 
                  command=self.search_in_log).grid(row=0, column=3)
    
    def create_status_bar(self, parent):
        """Crear barra de estado"""
        # Frame para barra de estado
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(5, 0))
        status_frame.columnconfigure(0, weight=1)
        
        # Etiqueta de estado
        self.status_label = ttk.Label(status_frame, text="Listo")
        self.status_label.grid(row=0, column=0, sticky=tk.W)
        
        # Etiqueta de formatos soportados
        formats_text = "Formatos: DOC, DOCX, TXT, HTML, RTF, CHM, MD"
        ttk.Label(status_frame, text=formats_text).grid(row=0, column=1, sticky=tk.E)
    
    def select_input_files(self):
        """Seleccionar archivos de entrada usando selector personalizado con panel lateral"""
        self.add_log_message("🔍 Abriendo selector de archivos personalizado con panel lateral...")
        
        # Crear ventana personalizada tipo gestor de archivos
        selector_window = tk.Toplevel(self.root)
        selector_window.title("🔍 Selector de Archivos - Gestor Personalizado")
        selector_window.geometry("800x600")
        selector_window.resizable(True, True)
        
        # Centrar ventana
        selector_window.transient(self.root)
        selector_window.grab_set()
        
        # Frame principal
        main_frame = ttk.Frame(selector_window)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # PANEL LATERAL IZQUIERDO - Discos y carpetas del sistema (más compacto)
        left_panel = ttk.Frame(main_frame, width=250)
        left_panel.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        left_panel.columnconfigure(0, weight=1)
        left_panel.rowconfigure(1, weight=1)
        
        # Título del panel lateral (más compacto)
        ttk.Label(left_panel, text="💾 Sistema", 
                 font=('TkDefaultFont', 10, 'bold')).grid(row=0, column=0, pady=(0, 5))
        
        # Treeview para mostrar discos y carpetas
        tree_frame = ttk.Frame(left_panel)
        tree_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        
        # Scrollbar para el treeview
        tree_scrollbar = ttk.Scrollbar(tree_frame)
        tree_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Treeview principal (más compacto)
        self.file_tree = ttk.Treeview(tree_frame, yscrollcommand=tree_scrollbar.set, show="tree", height=15)
        self.file_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_scrollbar.config(command=self.file_tree.yview)
        
        # PANEL DERECHO - Lista de archivos (más compacto)
        right_panel = ttk.Frame(main_frame)
        right_panel.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_panel.columnconfigure(0, weight=1)
        right_panel.rowconfigure(1, weight=1)
        
        # Barra de herramientas superior (más compacta)
        toolbar_frame = ttk.Frame(right_panel)
        toolbar_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        toolbar_frame.columnconfigure(1, weight=1)
        
        ttk.Label(toolbar_frame, text="📁 Ruta:").grid(row=0, column=0, padx=(0, 5))
        
        # Variable para la ruta actual
        self.current_path_var = tk.StringVar(value=os.getcwd())
        path_entry = ttk.Entry(toolbar_frame, textvariable=self.current_path_var, width=40)
        path_entry.grid(row=0, column=1, padx=(0, 5))
        
        # Botones de navegación (más compactos)
        ttk.Button(toolbar_frame, text="⬆️", 
                  command=self.go_up_directory, width=3).grid(row=0, column=2, padx=(0, 2))
        ttk.Button(toolbar_frame, text="🏠", 
                  command=self.go_home, width=3).grid(row=0, column=3, padx=(0, 2))
        ttk.Button(toolbar_frame, text="🔄", 
                  command=self.refresh_file_list, width=3).grid(row=0, column=4)
        
        # Lista de archivos con scrollbar (más compacta)
        list_frame = ttk.Frame(right_panel)
        list_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Listbox para archivos (más compacto)
        self.files_listbox = tk.Listbox(list_frame, selectmode=tk.EXTENDED, height=18)
        self.files_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar para archivos
        files_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.files_listbox.yview)
        files_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.files_listbox.configure(yscrollcommand=files_scrollbar.set)
        
        # Panel inferior con botones (más compacto)
        button_frame = ttk.Frame(right_panel)
        button_frame.grid(row=2, column=0, pady=(10, 0))
        
        ttk.Button(button_frame, text="✅ Seleccionar", 
                  command=lambda: self.select_files_from_custom_selector(selector_window)).grid(row=0, column=0, padx=(0, 5))
        
        ttk.Button(button_frame, text="📋 Todos", 
                  command=self.select_all_files_in_custom_selector).grid(row=0, column=1, padx=(0, 5))
        
        ttk.Button(button_frame, text="🗑️ Limpiar", 
                  command=self.clear_selection_in_custom_selector).grid(row=0, column=2, padx=(0, 5))
        
        ttk.Button(button_frame, text="❌ Cancelar", 
                  command=selector_window.destroy).grid(row=0, column=3)
        
        # Configurar expansión
        selector_window.columnconfigure(0, weight=1)
        selector_window.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        left_panel.rowconfigure(1, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        right_panel.rowconfigure(1, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Cargar contenido inicial
        self.populate_system_tree()
        self.refresh_file_list()
        
        # Centrar ventana
        selector_window.update_idletasks()
        x = (selector_window.winfo_screenwidth() // 2) - (selector_window.winfo_width() // 2)
        y = (selector_window.winfo_screenheight() // 2) - (selector_window.winfo_height() // 2)
        selector_window.geometry(f"+{x}+{y}")
        
        # Bind eventos
        self.file_tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        self.files_listbox.bind('<Double-Button-1>', self.on_file_double_click)
    
    def populate_system_tree(self):
        """Poblar el árbol del sistema con discos y carpetas"""
        try:
            # Limpiar árbol
            for item in self.file_tree.get_children():
                self.file_tree.delete(item)
            
            # Agregar directorio raíz
            root_item = self.file_tree.insert("", "end", text="💾 Sistema", values=["/"], open=True)
            
            # Agregar directorio home del usuario
            home_dir = os.path.expanduser("~")
            home_item = self.file_tree.insert(root_item, "end", text="🏠 Home", values=[home_dir], open=True)
            
            # Agregar directorios del usuario
            user_dirs = ['Desktop', 'Documents', 'Downloads', 'Videos', 'Music', 'Pictures']
            for dir_name in user_dirs:
                dir_path = os.path.join(home_dir, dir_name)
                if os.path.exists(dir_path):
                    icon = "📁" if dir_name in ['Documents', 'Downloads'] else "🖼️" if dir_name == 'Pictures' else "🎵" if dir_name == 'Music' else "🎬" if dir_name == 'Videos' else "🖥️"
                    self.file_tree.insert(home_item, "end", text=f"{icon} {dir_name}", values=[dir_path])
            
            # Agregar directorio actual
            current_dir = os.getcwd()
            if current_dir != home_dir:
                current_item = self.file_tree.insert(root_item, "end", text="📍 Directorio Actual", values=[current_dir], open=True)
                
                # Agregar subdirectorios del directorio actual
                try:
                    for item in os.listdir(current_dir):
                        item_path = os.path.join(current_dir, item)
                        if os.path.isdir(item_path):
                            self.file_tree.insert(current_item, "end", text=f"📁 {item}", values=[item_path])
                except PermissionError:
                    pass
            
            # Agregar discos montados - MOSTRAR TODOS
            try:
                import subprocess
                
                # Método 1: Intentar con df -h
                try:
                    result = subprocess.run(['df', '-h'], capture_output=True, text=True, timeout=10)
                    if result.returncode == 0:
                        lines = result.stdout.strip().split('\n')[1:]  # Saltar encabezado
                        for line in lines:
                            if line.strip():
                                parts = line.split()
                                if len(parts) >= 6:
                                    device = parts[0]
                                    size = parts[1]
                                    mount_point = parts[5]
                                    
                                    # Solo mostrar dispositivos de bloque importantes
                                    if (device.startswith('/dev/sd') or 
                                        device.startswith('/dev/nvme') or 
                                        device.startswith('/dev/mapper')):
                                        
                                        # Crear texto descriptivo
                                        if mount_point == '/':
                                            disk_text = f"💾 Sistema Raíz ({size})"
                                        elif mount_point == home_dir:
                                            disk_text = f"💾 Home ({size})"
                                        else:
                                            disk_text = f"💾 {os.path.basename(mount_point)} ({size})"
                                        
                                        # Agregar al árbol
                                        self.file_tree.insert(root_item, "end", text=disk_text, values=[mount_point])
                        self.add_log_message("✅ Información de discos obtenida con 'df'")
                    else:
                        self.add_log_message(f"⚠️ Comando 'df' falló, usando método alternativo")
                        raise Exception("df falló")
                        
                except Exception:
                    # Método 2: Leer /proc/mounts directamente
                    try:
                        with open('/proc/mounts', 'r') as f:
                            mounts = f.readlines()
                        
                        for line in mounts:
                            parts = line.strip().split()
                            if len(parts) >= 2:
                                device = parts[0]
                                mount_point = parts[1]
                                
                                # Solo mostrar dispositivos de bloque importantes
                                if (device.startswith('/dev/sd') or 
                                    device.startswith('/dev/nvme') or 
                                    device.startswith('/dev/mapper')):
                                    
                                    # Crear texto descriptivo
                                    if mount_point == '/':
                                        disk_text = "💾 Sistema Raíz"
                                    elif mount_point == home_dir:
                                        disk_text = "💾 Home"
                                    else:
                                        disk_text = f"💾 {os.path.basename(mount_point)}"
                                    
                                    # Agregar al árbol
                                    self.file_tree.insert(root_item, "end", text=disk_text, values=[mount_point])
                        
                        self.add_log_message("✅ Información de discos obtenida de /proc/mounts")
                        
                    except Exception as e2:
                        # Método 3: Solo mostrar directorios básicos
                        self.add_log_message(f"⚠️ No se pudo obtener información de discos, usando directorios básicos: {e2}")
                        
                        # Agregar directorios básicos del sistema
                        basic_dirs = ['/', home_dir]
                        for basic_dir in basic_dirs:
                            if os.path.exists(basic_dir):
                                if basic_dir == '/':
                                    disk_text = "💾 Sistema Raíz"
                                else:
                                    disk_text = "💾 Home"
                                self.file_tree.insert(root_item, "end", text=disk_text, values=[basic_dir])
                    
            except Exception as e:
                self.add_log_message(f"⚠️ Error general obteniendo información de discos: {e}")
            
            # Agregar directorios del sistema importantes
            system_dirs = ['/media', '/mnt']
            for sys_dir in system_dirs:
                if os.path.exists(sys_dir):
                    icon = "📁"
                    self.file_tree.insert(root_item, "end", text=f"{icon} {os.path.basename(sys_dir)}", values=[sys_dir])
            
            # Agregar directorios de medios si existen
            media_dir = "/media"
            if os.path.exists(media_dir):
                try:
                    media_items = os.listdir(media_dir)
                    if media_items:
                        media_item = self.file_tree.insert(root_item, "end", text="📱 Medios", values=[media_dir], open=True)
                        for item in media_items:
                            item_path = os.path.join(media_dir, item)
                            if os.path.isdir(item_path):
                                self.file_tree.insert(media_item, "end", text=f"💾 {item}", values=[item_path])
                except PermissionError:
                    pass
            
            self.add_log_message("✅ Árbol del sistema poblado correctamente")
            
        except Exception as e:
            self.add_log_message(f"❌ Error poblando árbol del sistema: {e}")
    
    def on_tree_select(self, event):
        """Manejar selección en el árbol del sistema"""
        selection = self.file_tree.selection()
        if selection:
            item = selection[0]
            values = self.file_tree.item(item, "values")
            if values and values[0]:
                new_path = values[0]
                if os.path.exists(new_path) and os.path.isdir(new_path):
                    self.current_path_var.set(new_path)
                    self.refresh_file_list()
    
    def refresh_file_list(self):
        """Actualizar lista de archivos del directorio actual"""
        try:
            current_path = self.current_path_var.get()
            if not os.path.exists(current_path) or not os.path.isdir(current_path):
                return
            
            # Limpiar lista
            self.files_listbox.delete(0, tk.END)
            
            # Agregar directorio padre
            parent_dir = os.path.dirname(current_path)
            if parent_dir != current_path:
                self.files_listbox.insert(tk.END, "📁 .. (Subir)")
            
            # Agregar subdirectorios
            try:
                items = os.listdir(current_path)
                dirs = []
                files = []
                
                for item in items:
                    item_path = os.path.join(current_path, item)
                    if os.path.isdir(item_path):
                        dirs.append(item)
                    elif os.path.isfile(item_path):
                        files.append(item)
                
                # Agregar directorios primero
                for dir_name in sorted(dirs):
                    self.files_listbox.insert(tk.END, f"📁 {dir_name}")
                
                # Agregar archivos soportados
                supported_extensions = {'.doc', '.docx', '.txt', '.html', '.htm', '.rtf', '.chm', '.md'}
                supported_files = []
                other_files = []
                
                for file_name in sorted(files):
                    ext = os.path.splitext(file_name)[1].lower()
                    if ext in supported_extensions:
                        supported_files.append(file_name)
                    else:
                        other_files.append(file_name)
                
                # Agregar archivos soportados primero
                for file_name in supported_files:
                    ext = os.path.splitext(file_name)[1].lower()
                    icon = "📄" if ext in ['.txt', '.md'] else "📝" if ext in ['.doc', '.docx'] else "🌐" if ext in ['.html', '.htm'] else "📋" if ext == '.rtf' else "📚" if ext == '.chm' else "📄"
                    self.files_listbox.insert(tk.END, f"{icon} {file_name}")
                
                # Agregar otros archivos
                for file_name in other_files:
                    self.files_listbox.insert(tk.END, f"📄 {file_name}")
                
                self.add_log_message(f"✅ Lista actualizada: {len(dirs)} directorios, {len(supported_files)} archivos soportados")
                
            except PermissionError:
                self.files_listbox.insert(tk.END, "❌ Sin permisos para acceder a este directorio")
            except Exception as e:
                self.files_listbox.insert(tk.END, f"❌ Error: {e}")
                
        except Exception as e:
            self.add_log_message(f"❌ Error actualizando lista: {e}")
    
    def go_up_directory(self):
        """Subir un nivel en el directorio"""
        current_path = self.current_path_var.get()
        parent_path = os.path.dirname(current_path)
        if parent_path != current_path:
            self.current_path_var.set(parent_path)
            self.refresh_file_list()
    
    def go_home(self):
        """Ir al directorio home"""
        home_path = os.path.expanduser("~")
        self.current_path_var.set(home_path)
        self.refresh_file_list()
    
    def on_file_double_click(self, event):
        """Manejar doble clic en archivos o directorios"""
        selection = self.files_listbox.curselection()
        if selection:
            index = selection[0]
            item_text = self.files_listbox.get(index)
            
            if item_text.startswith("📁 .."):
                self.go_up_directory()
            elif item_text.startswith("📁"):
                # Es un directorio
                dir_name = item_text[2:]  # Quitar el icono
                new_path = os.path.join(self.current_path_var.get(), dir_name)
                if os.path.exists(new_path) and os.path.isdir(new_path):
                    self.current_path_var.set(new_path)
                    self.refresh_file_list()
    
    def select_files_from_custom_selector(self, window):
        """Seleccionar archivos del selector personalizado"""
        selection = self.files_listbox.curselection()
        if not selection:
            messagebox.showwarning("Sin selección", "Selecciona al menos un archivo de la lista")
            return
        
        current_path = self.current_path_var.get()
        selected_files = []
        
        for index in selection:
            item_text = self.files_listbox.get(index)
            
            # Ignorar directorios y elementos especiales
            if item_text.startswith("📁") or item_text.startswith("❌") or item_text.startswith("📄 .."):
                continue
            
            # Extraer nombre del archivo (quitar icono)
            if item_text.startswith("📄") or item_text.startswith("📝") or item_text.startswith("🌐") or item_text.startswith("📋") or item_text.startswith("📚"):
                file_name = item_text[2:]  # Quitar icono
            else:
                file_name = item_text
            
            file_path = os.path.join(current_path, file_name)
            if os.path.exists(file_path) and os.path.isfile(file_path):
                selected_files.append(file_path)
        
        if selected_files:
            # Agregar archivos seleccionados
            self.input_files.extend(selected_files)
            self.update_files_list()
            self.add_log_message(f"✅ Agregados {len(selected_files)} archivos del selector personalizado")
            
            # Mostrar mensaje de éxito
            messagebox.showinfo("Archivos Agregados", 
                              f"Se agregaron {len(selected_files)} archivos a la lista de conversión")
            
            # Cerrar ventana
            window.destroy()
        else:
            messagebox.showwarning("Sin archivos válidos", "No se pudieron agregar archivos válidos")
    
    def select_all_files_in_custom_selector(self):
        """Seleccionar todos los archivos en el selector personalizado"""
        # Seleccionar todos los elementos que no sean directorios
        for i in range(self.files_listbox.size()):
            item_text = self.files_listbox.get(i)
            if not item_text.startswith("📁") and not item_text.startswith("❌") and not item_text.startswith("📄 .."):
                self.files_listbox.selection_set(i)
    
    def clear_selection_in_custom_selector(self):
        """Limpiar selección en el selector personalizado"""
        self.files_listbox.selection_clear(0, tk.END)
    
    def get_smart_initial_directory(self):
        """Obtener un directorio inicial inteligente"""
        # Prioridades para directorio inicial
        candidates = []
        
        # 1. Directorio actual
        current_dir = os.getcwd()
        candidates.append(current_dir)
        
        # 2. Directorio home del usuario
        home_dir = os.path.expanduser("~")
        candidates.append(home_dir)
        
        # 3. Directorio Desktop si existe
        desktop_dir = os.path.join(home_dir, "Desktop")
        if os.path.exists(desktop_dir):
            candidates.append(desktop_dir)
        
        # 4. Directorio Documents si existe
        documents_dir = os.path.join(home_dir, "Documents")
        if os.path.exists(documents_dir):
            candidates.append(documents_dir)
        
        # Retornar el primer candidato válido
        for candidate in candidates:
            if os.path.exists(candidate) and os.access(candidate, os.R_OK):
                return candidate
        
        # Si no se encuentra ninguno, usar el directorio actual
        return current_dir
    
    def select_input_directory(self):
        """Seleccionar directorio de entrada"""
        try:
            self.add_log_message("🔍 Abriendo selector de directorio...")
            
            directory = filedialog.askdirectory(
                title="Seleccionar directorio con archivos",
                initialdir=os.getcwd()
            )
            
            if directory:
                self.add_log_message(f"📁 Directorio seleccionado: {directory}")
                
                # Buscar archivos soportados en el directorio
                supported_extensions = {'.doc', '.docx', '.txt', '.html', '.htm', '.rtf', '.chm', '.md'}
                found_files = []
                
                self.add_log_message(f"🔍 Buscando archivos con extensiones: {', '.join(supported_extensions)}")
                
                for ext in supported_extensions:
                    ext_files = list(Path(directory).glob(f"*{ext}"))
                    if ext_files:
                        self.add_log_message(f"📋 Encontrados {len(ext_files)} archivos {ext}")
                        found_files.extend(ext_files)
                
                if found_files:
                    # Convertir a strings y verificar que son archivos válidos
                    valid_files = []
                    for file_path in found_files:
                        if file_path.is_file():
                            valid_files.append(str(file_path))
                    
                    if valid_files:
                        self.input_files.extend(valid_files)
                        self.update_files_list()
                        self.add_log_message(f"✅ Agregados {len(valid_files)} archivos válidos")
                        self.add_log_message(f"Encontrados {len(valid_files)} archivos en el directorio")
                    else:
                        self.add_log_message("❌ No se encontraron archivos válidos en el directorio")
                        messagebox.showwarning("Sin archivos válidos", "No se encontraron archivos válidos en el directorio")
                else:
                    self.add_log_message("❌ No se encontraron archivos soportados en el directorio")
                    messagebox.showwarning("Sin archivos", "No se encontraron archivos soportados en el directorio")
            else:
                self.add_log_message("ℹ️ No se seleccionó directorio")
                
        except Exception as e:
            self.add_log_message(f"❌ Error al seleccionar directorio: {str(e)}")
            messagebox.showerror("Error", f"Error al seleccionar directorio: {str(e)}")
    
    def select_output_directory(self):
        """Seleccionar directorio de salida"""
        directory = filedialog.askdirectory(title="Seleccionar directorio de salida")
        if directory:
            self.output_directory.set(directory)
    
    def clear_input_files(self):
        """Limpiar lista de archivos de entrada"""
        self.input_files.clear()
        self.update_files_list()
    
    def update_files_list(self):
        """Actualizar lista de archivos principal de la GUI"""
        # Verificar que el listbox principal existe
        if hasattr(self, 'main_files_listbox'):
            self.main_files_listbox.delete(0, tk.END)
            
            for file_path in self.input_files:
                filename = os.path.basename(file_path)
                self.main_files_listbox.insert(tk.END, filename)
        
        # Actualizar etiqueta de información
        if hasattr(self, 'files_info_label'):
            self.files_info_label.config(text=f"{len(self.input_files)} archivos seleccionados")
    
    def start_conversion(self):
        """Iniciar proceso de conversión"""
        if not self.input_files:
            messagebox.showwarning("Sin archivos", "Selecciona al menos un archivo para convertir")
            return
        
        if not os.path.exists(self.output_directory.get()):
            try:
                os.makedirs(self.output_directory.get())
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo crear el directorio de salida: {e}")
                return
        
        # Cambiar estado de los botones
        self.convert_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.is_converting = True
        
        # Iniciar conversión en hilo separado
        self.conversion_thread = threading.Thread(target=self.convert_files, daemon=True)
        self.conversion_thread.start()
        
        # Iniciar monitoreo del progreso
        self.root.after(100, self.check_conversion_progress)
    
    def convert_files(self):
        """Convertir archivos en hilo separado"""
        try:
            total_files = len(self.input_files)
            converted_files = 0
            
            self.conversion_queue.put(('log', f"Iniciando conversión de {total_files} archivos..."))
            
            for i, input_file in enumerate(self.input_files):
                if not self.is_converting:
                    break
                
                try:
                    # Actualizar progreso
                    progress = (i / total_files) * 100
                    self.conversion_queue.put(('progress', progress))
                    self.conversion_queue.put(('status', f"Convirtiendo {os.path.basename(input_file)}..."))
                    self.conversion_queue.put(('log', f"Procesando archivo {i+1}/{total_files}: {os.path.basename(input_file)}"))
                    
                    # Verificar que el archivo existe
                    if not os.path.exists(input_file):
                        self.conversion_queue.put(('log', f"✗ Error: El archivo {input_file} no existe"))
                        continue
                    
                    # Determinar archivo de salida
                    input_path = Path(input_file)
                    output_file = Path(self.output_directory.get()) / f"{input_path.stem}.epub"
                    
                    self.conversion_queue.put(('log', f"Archivo de entrada: {input_file}"))
                    self.conversion_queue.put(('log', f"Archivo de salida: {output_file}"))
                    
                    if self.converter:
                        # Usar convertidor principal
                        self.conversion_queue.put(('log', f"Usando convertidor principal..."))
                        success = self.converter.convert_to_epub(
                            input_file, 
                            str(output_file),
                            self.title_var.get() or None,
                            self.author_var.get() or None
                        )
                    else:
                        # Modo básico con pandoc
                        self.conversion_queue.put(('log', f"Usando modo básico con pandoc..."))
                        success = self.convert_with_pandoc(input_file, str(output_file))
                    
                    if success:
                        converted_files += 1
                        self.conversion_queue.put(('log', f"✓ {os.path.basename(input_file)} convertido exitosamente a {output_file}"))
                        
                        # Verificar que el archivo se creó
                        if output_file.exists():
                            file_size = output_file.stat().st_size
                            self.conversion_queue.put(('log', f"✓ Archivo EPUB creado: {file_size} bytes"))
                        else:
                            self.conversion_queue.put(('log', f"⚠ Advertencia: El archivo EPUB no se creó en {output_file}"))
                    else:
                        self.conversion_queue.put(('log', f"✗ Error al convertir {os.path.basename(input_file)}"))
                    
                except Exception as e:
                    self.conversion_queue.put(('log', f"✗ Error procesando {os.path.basename(input_file)}: {str(e)}"))
                    import traceback
                    self.conversion_queue.put(('log', f"Traceback: {traceback.format_exc()}"))
                
                # Pequeña pausa para no saturar la interfaz
                time.sleep(0.1)
            
            # Conversión completada
            self.conversion_queue.put(('progress', 100))
            self.conversion_queue.put(('status', f"Conversión completada: {converted_files}/{total_files} archivos"))
            self.conversion_queue.put(('log', f"Proceso completado. {converted_files} de {total_files} archivos convertidos"))
            
            # Verificar directorio de salida
            output_dir = Path(self.output_directory.get())
            if output_dir.exists():
                epub_files = list(output_dir.glob("*.epub"))
                self.conversion_queue.put(('log', f"Archivos EPUB en directorio de salida: {len(epub_files)}"))
                for epub_file in epub_files:
                    file_size = epub_file.stat().st_size
                    self.conversion_queue.put(('log', f"  • {epub_file.name} ({file_size} bytes)"))
            else:
                self.conversion_queue.put(('log', f"⚠ El directorio de salida {output_dir} no existe"))
            
        except Exception as e:
            self.conversion_queue.put(('log', f"Error general en conversión: {str(e)}"))
            import traceback
            self.conversion_queue.put(('log', f"Traceback completo: {traceback.format_exc()}"))
        finally:
            self.conversion_queue.put(('finished', None))
    
    def convert_with_pandoc(self, input_file, output_file):
        """Conversión básica usando pandoc"""
        try:
            self.conversion_queue.put(('log', f"Ejecutando pandoc: {input_file} -> {output_file}"))
            
            # Verificar que pandoc esté disponible
            pandoc_paths = ['/usr/bin/pandoc', '/usr/local/bin/pandoc', 'pandoc']
            pandoc_cmd = None
            
            for path in pandoc_paths:
                try:
                    result = subprocess.run([path, '--version'], 
                                          capture_output=True, text=True, check=True)
                    pandoc_cmd = path
                    break
                except (FileNotFoundError, subprocess.CalledProcessError):
                    continue
            
            if not pandoc_cmd:
                self.conversion_queue.put(('log', f"✗ Error: pandoc no está instalado o no está en el PATH"))
                return False
            
            self.conversion_queue.put(('log', f"Pandoc encontrado en: {pandoc_cmd}"))
            
            # Crear directorio de salida si no existe
            output_path = Path(output_file)
            output_dir = output_path.parent
            
            # Si el directorio es relativo y está vacío, usar directorio actual
            if str(output_dir) == '.':
                output_dir = Path.cwd()
            
            if not output_dir.exists():
                output_dir.mkdir(parents=True, exist_ok=True)
                self.conversion_queue.put(('log', f"Directorio de salida creado: {output_dir}"))
            
            self.conversion_queue.put(('log', f"Directorio de salida: {output_dir}"))
            
            # Comando pandoc básico
            cmd = [pandoc_cmd, input_file, '-o', output_file, '--toc']
            self.conversion_queue.put(('log', f"Comando: {' '.join(cmd)}"))
            
            # Ejecutar pandoc
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            if result.returncode == 0:
                self.conversion_queue.put(('log', f"✓ Pandoc ejecutado exitosamente"))
                
                # Verificar que el archivo se creó
                if os.path.exists(output_file):
                    file_size = os.path.getsize(output_file)
                    self.conversion_queue.put(('log', f"✓ Archivo EPUB creado: {file_size} bytes"))
                    return True
                else:
                    self.conversion_queue.put(('log', f"⚠ Advertencia: El archivo EPUB no se creó en {output_file}"))
                    return False
            else:
                self.conversion_queue.put(('log', f"✗ Pandoc falló con código {result.returncode}"))
                if result.stderr:
                    self.conversion_queue.put(('log', f"Error de pandoc: {result.stderr}"))
                return False
                
        except subprocess.CalledProcessError as e:
            self.conversion_queue.put(('log', f"✗ Error de subproceso: {e}"))
            if e.stderr:
                self.conversion_queue.put(('log', f"stderr: {e.stderr}"))
            if e.stdout:
                self.conversion_queue.put(('log', f"stdout: {e.stdout}"))
            return False
        except Exception as e:
            self.conversion_queue.put(('log', f"✗ Error inesperado en pandoc: {e}"))
            import traceback
            self.conversion_queue.put(('log', f"Traceback: {traceback.format_exc()}"))
            return False
    
    def check_conversion_progress(self):
        """Verificar progreso de la conversión"""
        try:
            while True:
                msg_type, msg_data = self.conversion_queue.get_nowait()
                
                if msg_type == 'progress':
                    self.progress_var.set(msg_data)
                elif msg_type == 'status':
                    self.progress_label.config(text=msg_data)
                elif msg_type == 'log':
                    self.add_log_message(msg_data)
                elif msg_type == 'finished':
                    self.conversion_finished()
                    return
                
        except queue.Empty:
            pass
        
        if self.is_converting:
            self.root.after(100, self.check_conversion_progress)
    
    def conversion_finished(self):
        """Conversión finalizada"""
        self.is_converting = False
        self.convert_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.progress_var.set(0)
        self.progress_label.config(text="Conversión completada")
        
        # Mostrar mensaje de finalización
        messagebox.showinfo("Completado", "Proceso de conversión finalizado")
    
    def stop_conversion(self):
        """Detener conversión"""
        self.is_converting = False
        self.conversion_queue.put(('status', 'Conversión detenida por el usuario'))
        self.conversion_queue.put(('log', 'Conversión detenida por el usuario'))
    
    def add_log_message(self, message):
        """Agregar mensaje al log con mejor formato"""
        timestamp = time.strftime("%H:%M:%S")
        
        # Determinar el tipo de mensaje para colorearlo
        if "ERROR" in message.upper() or "❌" in message:
            tag = "error"
            color = "#dc3545"  # Rojo
        elif "WARNING" in message.upper() or "⚠️" in message:
            tag = "warning"
            color = "#ffc107"  # Amarillo
        elif "ÉXITO" in message.upper() or "✓" in message or "SUCCESS" in message.upper():
            tag = "success"
            color = "#28a745"  # Verde
        elif "INFO" in message.upper() or "ℹ️" in message:
            tag = "info"
            color = "#17a2b8"  # Azul
        else:
            tag = "normal"
            color = "#212529"  # Negro
        
        # Crear tag si no existe
        if tag not in self.log_text.tag_names():
            self.log_text.tag_configure(tag, foreground=color)
        
        # Insertar mensaje con formato
        formatted_message = f"[{timestamp}] {message}\n"
        start_pos = self.log_text.index(tk.END)
        self.log_text.insert(tk.END, formatted_message)
        end_pos = self.log_text.index(tk.END)
        
        # Aplicar color al mensaje
        self.log_text.tag_add(tag, start_pos, end_pos)
        
        # Auto-scroll al final
        self.log_text.see(tk.END)
        
        # Limitar el número de líneas para evitar que crezca demasiado
        lines = int(self.log_text.index(tk.END).split('.')[0])
        if lines > 1000:  # Mantener solo las últimas 1000 líneas
            self.log_text.delete("1.0", "100.0")
    
    def clear_log(self):
        """Limpiar log"""
        if messagebox.askyesno("Limpiar Log", "¿Estás seguro de que quieres limpiar todo el registro de actividad?"):
            self.log_text.delete(1.0, tk.END)
            self.add_log_message("ℹ️ Log limpiado por el usuario")
    
    def save_log(self):
        """Guardar log en archivo"""
        filename = filedialog.asksaveasfilename(
            title="Guardar log como",
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.log_text.get(1.0, tk.END))
                messagebox.showinfo("Éxito", "Log guardado correctamente")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar el log: {e}")
    
    def copy_log(self):
        """Copiar todo el log al portapapeles"""
        try:
            log_content = self.log_text.get(1.0, tk.END)
            if log_content.strip():
                self.root.clipboard_clear()
                self.root.clipboard_append(log_content)
                messagebox.showinfo("Éxito", "Log copiado al portapapeles")
            else:
                messagebox.showwarning("Log vacío", "No hay contenido para copiar")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo copiar el log: {e}")
    
    def search_in_log(self):
        """Buscar texto en el log"""
        # Crear ventana de búsqueda
        search_window = tk.Toplevel(self.root)
        search_window.title("🔍 Buscar en Log")
        search_window.geometry("400x150")
        search_window.resizable(False, False)
        search_window.transient(self.root)
        search_window.grab_set()
        
        # Centrar ventana
        search_window.update_idletasks()
        x = (search_window.winfo_screenwidth() // 2) - (search_window.winfo_width() // 2)
        y = (search_window.winfo_screenheight() // 2) - (search_window.winfo_height() // 2)
        search_window.geometry(f"+{x}+{y}")
        
        # Frame principal
        main_frame = ttk.Frame(search_window, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Campo de búsqueda
        ttk.Label(main_frame, text="Buscar:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        search_var = tk.StringVar()
        search_entry = ttk.Entry(main_frame, textvariable=search_var, width=40)
        search_entry.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        search_entry.focus()
        
        # Botones
        ttk.Button(main_frame, text="🔍 Buscar", 
                  command=lambda: self.perform_search(search_var.get(), search_window)).grid(row=2, column=0, padx=(0, 10))
        ttk.Button(main_frame, text="❌ Cerrar", 
                  command=search_window.destroy).grid(row=2, column=1)
        
        # Configurar grid
        main_frame.columnconfigure(0, weight=1)
        
        # Bind Enter key
        search_entry.bind('<Return>', lambda e: self.perform_search(search_var.get(), search_window))
    
    def perform_search(self, search_term, search_window):
        """Realizar búsqueda en el log"""
        if not search_term.strip():
            messagebox.showwarning("Búsqueda vacía", "Por favor ingresa un término de búsqueda")
            return
        
        # Limpiar búsquedas anteriores
        self.log_text.tag_remove("search_result", "1.0", tk.END)
        
        # Buscar en el log
        content = self.log_text.get(1.0, tk.END)
        search_term_lower = search_term.lower()
        content_lower = content.lower()
        
        if search_term_lower in content_lower:
            # Encontrar todas las ocurrencias
            start_pos = "1.0"
            count = 0
            
            while True:
                pos = self.log_text.search(search_term, start_pos, tk.END, nocase=True)
                if not pos:
                    break
                
                end_pos = f"{pos}+{len(search_term)}c"
                self.log_text.tag_add("search_result", pos, end_pos)
                start_pos = end_pos
                count += 1
            
            # Configurar tag de búsqueda
            self.log_text.tag_configure("search_result", background="#fff3cd", foreground="#856404")
            
            # Ir a la primera ocurrencia
            first_pos = self.log_text.search(search_term, "1.0", tk.END, nocase=True)
            if first_pos:
                self.log_text.see(first_pos)
            
            messagebox.showinfo("Búsqueda completada", f"Se encontraron {count} coincidencias")
        else:
            messagebox.showinfo("Sin resultados", f"No se encontró '{search_term}' en el log")
        
        search_window.destroy()
    
    def open_output_directory(self):
        """Abrir directorio de salida"""
        output_dir = self.output_directory.get()
        if os.path.exists(output_dir):
            try:
                if sys.platform == "win32":
                    os.startfile(output_dir)
                elif sys.platform == "darwin":
                    subprocess.run(["open", output_dir])
                else:
                    subprocess.run(["xdg-open", output_dir])
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir el directorio: {e}")
        else:
            messagebox.showwarning("Directorio no existe", "El directorio de salida no existe")

def main():
    """Función principal"""
    root = tk.Tk()
    
    # Configurar icono si está disponible
    try:
        root.iconbitmap('icon.ico')
    except:
        pass
    
    app = EpubConverterGUI(root)
    
    # Centrar ventana
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    # Iniciar aplicación
    root.mainloop()

if __name__ == "__main__":
    main()
