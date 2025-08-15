# 🖥️ Interfaz Gráfica para Convertidor EPUB

**Interfaz visual intuitiva y moderna** para convertir documentos a EPUB sin necesidad de comandos de terminal.

## ✨ Características de la GUI

- **🎨 Interfaz Moderna**: Diseño limpio y profesional con Tkinter
- **📁 Navegador de Sistema Inteligente**: Árbol completo con discos y carpetas
- **⚡ Conversión por Lotes**: Procesa múltiples archivos simultáneamente
- **📊 Log Avanzado**: Panel de registro con colores y funcionalidades
- **🎯 Configuración Fácil**: Título, autor y directorio personalizables
- **🛡️ Manejo Robusto**: Continúa funcionando aunque fallen algunos archivos

## 🚀 Instalación Rápida

### 1. Clonar el Repositorio
```bash
git clone <repositorio-gui-converter>
cd gui-converter
```

### 2. Instalar Dependencias del Sistema
```bash
sudo bash install.sh
```

### 3. Lanzar la Interfaz Gráfica
```bash
./launch_gui.sh
```

## 📋 Requisitos del Sistema

- **Sistema Operativo**: Linux (Ubuntu, Debian, Arch, Fedora, Garuda)
- **Python**: 3.8 o superior
- **Tkinter**: Interfaz gráfica (incluido con Python)
- **Dependencias**: pandoc, calibre, extract_chmLib, antiword
- **Permisos**: Acceso de usuario normal (no root)

## 🖥️ Funcionamiento de la Interfaz

### 🏗️ **Arquitectura de la GUI**

```
┌─────────────────────────────────────────────────────────────┐
│                    Convertidor Multi-Formato a EPUB        │
├─────────────────────────────────────────────────────────────┤
│ 📁 Archivos de Entrada                                     │
│ [📄 Seleccionar Archivos] [🗑️ Limpiar] [📋 Lista]        │
├─────────────────────────────────────────────────────────────┤
│ ⚙️ Configuración                                           │
│ Título: [________________] Autor: [________________]      │
│ Salida: [./epub_output] [📁 Explorar]                     │
├─────────────────────────────────────────────────────────────┤
│ 🚀 Conversión                                              │
│ [🚀 Iniciar Conversión] [⏹️ Detener] [📊 Progreso]       │
├─────────────────────────────────────────────────────────────┤
│ 📊 Registro de Actividad                                   │
│ [🔍 Buscar] [📋 Copiar] [💾 Guardar] [🗑️ Limpiar]       │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Log detallado con colores...                           │ │
│ │ ✅ Conversión exitosa                                   │ │
│ │ ⚠️ Advertencia sobre herramienta                       │ │
│ │ ❌ Error en archivo específico                          │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### 📁 **Selector de Archivos Inteligente**

#### **Navegador de Sistema Completo**
- **🌳 Árbol Izquierdo**: Navegación por sistema de archivos
  - 🏠 **Home**: Directorio del usuario
  - 💾 **Discos**: Unidades montadas detectadas automáticamente
  - 📁 **Sistema**: Directorios importantes (/media, /mnt)
  - 🔄 **Actualización**: Botón para refrescar la vista

#### **Vista de Archivos Derecha**
- **📋 Lista de Archivos**: Archivos del directorio actual
- **🔍 Filtros Automáticos**: Solo muestra formatos soportados
- **📱 Selección Múltiple**: Ctrl+Click para seleccionar varios
- **📁 Navegación**: Botones para subir directorio y ir a home

#### **Detección Inteligente de Discos**
```python
def populate_system_tree(self):
    # Método 1: df -h (con información de tamaño)
    # Método 2: /proc/mounts (fallback)
    # Método 3: Directorios básicos (emergencia)
    
    # Siempre funciona, nunca falla completamente
```

### ⚙️ **Panel de Configuración**

#### **Metadatos del Libro**
- **📖 Título**: Nombre que aparecerá en el EPUB
- **✍️ Autor**: Nombre del autor del documento
- **📁 Directorio de Salida**: Dónde guardar los EPUBs generados

#### **Validación Automática**
- ✅ **Campos Requeridos**: Título y autor son obligatorios
- 🔍 **Rutas Válidas**: Verifica que el directorio de salida sea accesible
- 📝 **Formato Correcto**: Sanitiza entradas del usuario

### 🔄 **Sistema de Conversión**

#### **Procesamiento Inteligente**
```python
def start_conversion(self):
    # 1. Valida configuración
    # 2. Prepara archivos para conversión
    # 3. Ejecuta conversión en hilo separado
    # 4. Actualiza progreso en tiempo real
    # 5. Maneja errores sin interrumpir el proceso
```

#### **Conversión por Lotes**
- **📦 Procesamiento Paralelo**: Múltiples archivos simultáneamente
- **⏱️ Progreso Individual**: Barra de progreso por archivo
- **🔄 Continuidad**: Si falla un archivo, continúa con los demás
- **📊 Estadísticas**: Resumen final de conversiones exitosas/fallidas

### 📊 **Panel de Log Avanzado**

#### **Sistema de Colores Inteligente**
- **🔵 INFO**: Información general (azul)
- **🟡 WARNING**: Advertencias no críticas (amarillo)
- **🔴 ERROR**: Errores que impiden la conversión (rojo)
- **🟢 SUCCESS**: Operaciones exitosas (verde)

#### **Funcionalidades del Log**
- **🔍 Búsqueda**: Encuentra mensajes específicos rápidamente
- **📋 Copia**: Copia el log completo al portapapeles
- **💾 Guardado**: Exporta el log a archivo de texto
- **🗑️ Limpieza**: Borra el log con confirmación
- **📱 Scroll**: Navegación fluida por mensajes largos

## 🛠️ Funcionalidades Técnicas

### 🧵 **Procesamiento Multi-hilo**

```python
class ConversionThread(threading.Thread):
    def __init__(self, converter, files, config):
        # Ejecuta conversión en hilo separado
        # No bloquea la interfaz gráfica
        # Comunica progreso vía cola de mensajes
```

### 📡 **Comunicación en Tiempo Real**

```python
def update_progress(self):
    # Recibe mensajes de la cola de conversión
    # Actualiza interfaz sin bloquear
    # Maneja diferentes tipos de mensajes
```

### 🛡️ **Manejo Robusto de Errores**

```python
def safe_convert_file(self, file_path):
    try:
        # Intenta conversión principal
        return self.converter.convert_to_epub(file_path)
    except Exception as e:
        # Registra error en log
        # Continúa con siguiente archivo
        # No interrumpe el proceso completo
```

## 🎨 Personalización de la Interfaz

### 🎯 **Temas y Estilos**
- **🌞 Tema Claro**: Interfaz limpia y moderna
- **🌙 Tema Oscuro**: Opción para reducir fatiga visual
- **🔧 Colores Personalizables**: Paleta de colores configurable

### 📱 **Responsividad**
- **📐 Redimensionable**: Ventana adaptable a diferentes resoluciones
- **📱 Mínimo Tamaño**: 600x400 píxeles para compatibilidad
- **🔍 Escalado**: Elementos se adaptan al tamaño de ventana

### ⌨️ **Atajos de Teclado**
- **Ctrl+O**: Abrir selector de archivos
- **Ctrl+S**: Guardar log
- **Ctrl+F**: Buscar en log
- **Ctrl+L**: Limpiar log
- **F5**: Actualizar vista de archivos

## 🔧 Integración con el Motor

### 🔗 **Comunicación con doc_to_epub.py**

```python
try:
    from doc_to_epub import MultiFormatToEpubConverter
    CONVERTER_AVAILABLE = True
    self.converter = MultiFormatToEpubConverter()
except ImportError:
    CONVERTER_AVAILABLE = False
    # Modo básico sin motor de conversión
```

### 📦 **Modo Básico vs. Completo**

#### **Modo Completo** (con motor)
- ✅ **Conversión Real**: Convierte archivos a EPUB
- ✅ **Formato Completo**: Soporta todos los formatos
- ✅ **Metadatos**: Título y autor personalizables

#### **Modo Básico** (sin motor)
- ⚠️ **Solo Interfaz**: No convierte archivos
- ⚠️ **Demo**: Muestra funcionalidad de la GUI
- ⚠️ **Instalación**: Guía para instalar dependencias

## 🐛 Solución de Problemas

### ❌ **Error: "Tkinter no está disponible"**
```bash
# Ubuntu/Debian
sudo apt install python3-tk

# Arch/Garuda
sudo pacman -S tk

# Fedora
sudo dnf install python3-tkinter
```

### ⚠️ **Advertencias sobre herramientas**
- **calibre**: Mejora calidad EPUB (no crítico)
- **extract_chmLib**: Necesario solo para archivos CHM
- **antiword**: Necesario solo para archivos RTF

### 🔍 **Archivos no visibles en selector**
- Verifica extensiones soportadas (.doc, .docx, .txt, .html, .rtf, .chm)
- Usa botón "🔄 Actualizar" en selector
- Navega manualmente por carpetas
- Verifica permisos de lectura

### 🖥️ **Problemas de interfaz gráfica**
```bash
# Verificar variables de entorno
echo $DISPLAY

# Reiniciar servidor X si es necesario
sudo systemctl restart display-manager

# Verificar drivers de gráficos
lspci | grep -i vga
```

## 🔄 Mantenimiento y Actualizaciones

### 🔍 **Verificar Estado del Sistema**
```bash
# Verificar dependencias
./launch_gui.sh

# Verificar Python y Tkinter
python3 -c "import tkinter; print('Tkinter OK')"

# Verificar herramientas de conversión
which pandoc
which calibre
```

### 🧹 **Limpieza de Archivos**
```bash
# Limpiar archivos temporales
rm -rf /tmp/epub_converter_*

# Limpiar logs antiguos
find . -name "*.log" -mtime +30 -delete

# Limpiar archivos de salida antiguos
find ./epub_output -name "*.epub" -mtime +90 -delete
```

### 📦 **Actualizar la GUI**
```bash
# Actualizar desde repositorio
git pull origin main

# Reinstalar dependencias si es necesario
sudo bash install.sh

# Reiniciar la aplicación
./launch_gui.sh
```

## 🧪 Testing y Validación

### ✅ **Verificar Funcionalidad Básica**
```bash
# Lanzar GUI
./launch_gui.sh

# Verificar elementos visuales
# - Título principal visible
# - Botones funcionales
# - Selector de archivos abre
# - Log muestra mensajes
```

### 🔍 **Test de Conversión**
```bash
# Crear archivo de prueba
echo "Texto de prueba" > test.txt

# Convertir usando GUI
# 1. Seleccionar test.txt
# 2. Configurar título y autor
# 3. Iniciar conversión
# 4. Verificar archivo EPUB generado
```

### 📊 **Validar Log y Errores**
- **Mensajes de Log**: Verificar colores y formato
- **Manejo de Errores**: Probar con archivos corruptos
- **Interfaz Responsiva**: Redimensionar ventana
- **Navegación**: Probar selector de archivos

## 📄 Licencia

Este proyecto está licenciado bajo **GPLv3** - GNU General Public License v3.0.

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Por favor:

1. **Fork** el repositorio
2. **Crea** una rama para tu feature
3. **Commit** tus cambios
4. **Push** a la rama
5. **Abre** un Pull Request

### 🎨 **Áreas de Contribución**
- **Interfaz de Usuario**: Mejoras visuales y UX
- **Funcionalidades**: Nuevas características
- **Testing**: Pruebas y validación
- **Documentación**: Mejoras en README y guías

## 📞 Soporte

Si encuentras problemas:

1. **Revisa** el panel de log de la GUI
2. **Verifica** que las dependencias estén instaladas
3. **Consulta** la sección de solución de problemas
4. **Abre** un issue en el repositorio

### 🆘 **Información para Reportes**
- **Sistema Operativo**: Distribución y versión
- **Python**: Versión instalada
- **Error**: Mensaje exacto del error
- **Pasos**: Cómo reproducir el problema
- **Log**: Contenido del panel de log

---

**🎯 ¡Interfaz gráfica moderna y fácil de usar para convertir tus documentos!**
