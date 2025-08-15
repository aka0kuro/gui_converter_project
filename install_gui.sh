#!/bin/bash

# ==========================================
# Instalador de la Interfaz Gráfica EPUB
# ==========================================

set -e

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Funciones de logging
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verificar que no se ejecute como root
if [[ $EUID -eq 0 ]]; then
    print_error "Este script no debe ejecutarse como root"
    print_info "Ejecuta: sudo ./install_gui.sh ejecutándolo con sudo"
    exit 1
fi

print_info "Instalando Interfaz Gráfica para Convertidor EPUB..."

# Detectar sistema operativo
detect_system() {
    if command -v apt &> /dev/null; then
        echo "debian"
    elif command -v pacman &> /dev/null; then
        echo "arch"
    elif command -v dnf &> /dev/null; then
        echo "fedora"
    else
        echo "unknown"
    fi
}

SYSTEM=$(detect_system)
print_info "Sistema detectado: $SYSTEM"

# Actualizar sistema
update_system() {
    print_info "Actualizando sistema..."
    case $SYSTEM in
        "debian")
            sudo apt update
            ;;
        "arch")
            sudo pacman -Sy
            ;;
        "fedora")
            sudo dnf update -y
            ;;
    esac
}

# Instalar dependencias básicas
install_basic_deps() {
    print_info "Instalando dependencias básicas..."
    case $SYSTEM in
        "debian")
            sudo apt install -y python3 python3-pip python3-tk git
            ;;
        "arch")
            sudo pacman -S --noconfirm python python-pip tk git
            ;;
        "fedora")
            sudo dnf install -y python3 python3-pip python3-tkinter git
            ;;
    esac
}

# Instalar pandoc (para conversión real)
install_pandoc() {
    print_info "Instalando pandoc..."
    case $SYSTEM in
        "debian")
            sudo apt install -y pandoc
            ;;
        "arch")
            sudo pacman -S --noconfirm pandoc
            ;;
        "fedora")
            sudo dnf install -y pandoc
            ;;
    esac
}

# Instalar calibre (opcional, mejora calidad)
install_calibre() {
    print_info "Instalando calibre (opcional)..."
    case $SYSTEM in
        "debian")
            sudo apt install -y calibre
            ;;
        "arch")
            sudo pacman -S --noconfirm calibre
            ;;
        "fedora")
            sudo dnf install -y calibre
            ;;
    esac
}

# Instalar herramientas para CHM
install_chm_tools() {
    print_info "Instalando herramientas para archivos CHM..."
    case $SYSTEM in
        "debian")
            sudo apt install -y libchm-bin
            ;;
        "arch")
            sudo pacman -S --noconfirm libchm
            ;;
        "fedora")
            sudo dnf install -y libchm
            ;;
    esac
}

# Instalar herramientas para RTF
install_rtf_tools() {
    print_info "Instalando herramientas para archivos RTF..."
    case $SYSTEM in
        "debian")
            sudo apt install -y antiword
            ;;
        "arch")
            sudo pacman -S --noconfirm antiword
            ;;
        "fedora")
            sudo dnf install -y antiword
            ;;
    esac
}

# Instalar dependencias Python
install_python_deps() {
    print_info "Instalando dependencias Python..."
    pip3 install --user chardet python-magic beautifulsoup4 lxml
}

# Verificar instalación
verify_installation() {
    print_info "Verificando instalación..."
    
    # Verificar Python
    if command -v python3 &> /dev/null; then
        print_success "✓ Python3 está instalado"
    else
        print_error "✗ Python3 no está instalado"
        return 1
    fi
    
    # Verificar Tkinter
    if python3 -c "import tkinter; print('Tkinter OK')" &> /dev/null; then
        print_success "✓ Tkinter está disponible"
    else
        print_error "✗ Tkinter no está disponible"
        return 1
    fi
    
    # Verificar pandoc (opcional)
    if command -v pandoc &> /dev/null; then
        print_success "✓ pandoc está instalado (conversión real disponible)"
    else
        print_warning "⚠ pandoc no está instalado (solo modo demo)"
    fi
    
    # Verificar herramientas opcionales
    if command -v calibre &> /dev/null; then
        print_success "✓ calibre está instalado"
    else
        print_warning "⚠ calibre no está instalado (funcionalidad limitada)"
    fi
    
    if command -v extract_chmLib &> /dev/null; then
        print_success "✓ extract_chmLib está instalado"
    else
        print_warning "⚠ extract_chmLib no está instalado (funcionalidad limitada)"
    fi
    
    if command -v antiword &> /dev/null; then
        print_success "✓ antiword está instalado"
    else
        print_warning "⚠ antiword no está instalado (funcionalidad limitada)"
    fi
    
    return 0
}

# Crear script de lanzamiento
create_launcher() {
    print_info "Creando script de lanzamiento..."
    
    cat > launch_gui.sh << 'EOF'
#!/bin/bash

# ==========================================
# Lanzador de la Interfaz Gráfica EPUB
# ==========================================

echo "🚀 Lanzando Interfaz Gráfica para Convertidor EPUB..."

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 no está instalado"
    echo "Ejecuta: sudo bash install_gui.sh"
    exit 1
fi

# Verificar Tkinter
if ! python3 -c "import tkinter" &> /dev/null; then
    echo "❌ Tkinter no está disponible"
    echo "Ejecuta: sudo bash install_gui.sh"
    exit 1
fi

# Verificar motor de conversión (opcional)
if [ -f "../doc_to_epub_project/doc_to_epub.py" ]; then
    echo "✅ Motor de conversión detectado"
    export PYTHONPATH="../doc_to_epub_project:$PYTHONPATH"
else
    echo "⚠️ Motor de conversión no encontrado (modo demo)"
fi

# Lanzar GUI
echo "🎨 Iniciando interfaz gráfica..."
python3 gui_converter.py

EOF

    chmod +x launch_gui.sh
    print_success "✓ Script de lanzamiento creado"
}

# Función principal
main() {
    print_info "Iniciando instalación de la Interfaz Gráfica EPUB..."
    
    update_system
    install_basic_deps
    install_pandoc
    install_calibre
    install_chm_tools
    install_rtf_tools
    install_python_deps
    create_launcher
    
    if verify_installation; then
        print_success "✅ Instalación completada exitosamente!"
        print_info "Para lanzar la GUI: ./launch_gui.sh"
        print_info "Para instalar motor de conversión: ../doc_to_epub_project/install_motor.sh"
    else
        print_error "❌ La instalación falló. Revisa los errores arriba."
        exit 1
    fi
}

# Ejecutar instalación
main "$@"
