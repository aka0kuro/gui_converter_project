#!/bin/bash

# Script para lanzar la interfaz gráfica del convertidor
# Este script verifica las dependencias y lanza la GUI

set -e

# Colores para la salida
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Función para imprimir mensajes con colores
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[ÉXITO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[ADVERTENCIA]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Función para verificar si Python está instalado
check_python() {
    if command -v python3 >/dev/null 2>&1; then
        PYTHON_CMD="python3"
        print_success "Python 3 encontrado: $(python3 --version)"
        return 0
    elif command -v python >/dev/null 2>&1; then
        PYTHON_CMD="python"
        print_success "Python encontrado: $(python --version)"
        return 0
    else
        print_error "Python no está instalado"
        return 1
    fi
}

# Función para verificar si tkinter está disponible
check_tkinter() {
    print_status "Verificando tkinter..."
    
    if $PYTHON_CMD -c "import tkinter; print('tkinter disponible')" 2>/dev/null; then
        print_success "tkinter está disponible"
        return 0
    else
        print_error "tkinter no está disponible"
        print_status "Instalando tkinter..."
        
        # Intentar instalar tkinter según la distribución
        if command -v apt >/dev/null 2>&1; then
            sudo apt install -y python3-tk
        elif command -v pacman >/dev/null 2>&1; then
            sudo pacman -S --noconfirm tk
        elif command -v dnf >/dev/null 2>&1; then
            sudo dnf install -y tkinter
        else
            print_error "No se pudo instalar tkinter automáticamente"
            print_status "Instala tkinter manualmente para tu distribución"
            return 1
        fi
        
        # Verificar nuevamente
        if $PYTHON_CMD -c "import tkinter; print('tkinter disponible')" 2>/dev/null; then
            print_success "tkinter instalado correctamente"
            return 0
        else
            print_error "No se pudo instalar tkinter"
            return 1
        fi
    fi
}

# Función para verificar si el convertidor está disponible
check_converter() {
    if [[ -f "doc_to_epub.py" ]]; then
        print_success "Convertidor principal encontrado"
        return 0
    else
        print_warning "Convertidor principal no encontrado"
        print_status "La GUI funcionará en modo básico (solo pandoc)"
        return 1
    fi
}

# Función para verificar si pandoc está instalado
check_pandoc() {
    if command -v pandoc >/dev/null 2>&1; then
        print_success "Pandoc encontrado: $(pandoc --version | head -n1)"
        return 0
    else
        print_error "Pandoc no está instalado"
        print_status "Instalando pandoc..."
        
        # Intentar instalar pandoc según la distribución
        if command -v apt >/dev/null 2>&1; then
            sudo apt install -y pandoc
        elif command -v pacman >/dev/null 2>&1; then
            sudo pacman -S --noconfirm pandoc
        elif command -v dnf >/dev/null 2>&1; then
            sudo dnf install -y pandoc
        else
            print_error "No se pudo instalar pandoc automáticamente"
            print_status "Instala pandoc manualmente para tu distribución"
            return 1
        fi
        
        # Verificar nuevamente
        if command -v pandoc >/dev/null 2>&1; then
            print_success "Pandoc instalado correctamente"
            return 0
        else
            print_error "No se pudo instalar pandoc"
            return 1
        fi
    fi
}

# Función para verificar e instalar extract_chmLib
check_extract_chmlib() {
    if command -v extract_chmLib >/dev/null 2>&1; then
        print_success "extract_chmLib encontrado"
        return 0
    else
        print_warning "extract_chmLib no está instalado"
        print_status "Instalando extract_chmLib..."
        
        # Intentar instalar según la distribución
        if command -v apt >/dev/null 2>&1; then
            sudo apt install -y libchm-bin
        elif command -v pacman >/dev/null 2>&1; then
            sudo pacman -S --noconfirm libchm
        elif command -v dnf >/dev/null 2>&1; then
            sudo dnf install -y libchm
        else
            print_warning "No se pudo instalar extract_chmLib automáticamente"
            print_status "Instala libchm manualmente para tu distribución"
            return 1
        fi
        
        # Verificar nuevamente
        if command -v extract_chmLib >/dev/null 2>&1; then
            print_success "extract_chmLib instalado correctamente"
            return 0
        else
            print_warning "No se pudo instalar extract_chmLib"
            return 1
        fi
    fi
}

# Función para verificar e instalar antiword
check_antiword() {
    if command -v antiword >/dev/null 2>&1; then
        print_success "antiword encontrado"
        return 0
    else
        print_warning "antiword no está instalado"
        print_status "Instalando antiword..."
        
        # Intentar instalar según la distribución
        if command -v apt >/dev/null 2>&1; then
            sudo apt install -y antiword
        elif command -v pacman >/dev/null 2>&1; then
            sudo pacman -S --noconfirm antiword
        elif command -v dnf >/dev/null 2>&1; then
            sudo dnf install -y antiword
        else
            print_warning "No se pudo instalar antiword automáticamente"
            print_status "Instala antiword manualmente para tu distribución"
            return 1
        fi
        
        # Verificar nuevamente
        if command -v antiword >/dev/null 2>&1; then
            print_success "antiword instalado correctamente"
            return 0
        else
            print_warning "No se pudo instalar antiword"
            return 1
        fi
    fi
}

# Función para instalar dependencias de Python
install_python_deps() {
    print_status "Instalando dependencias de Python..."
    
    # Crear entorno virtual si no existe
    if [[ ! -d "venv" ]]; then
        print_status "Creando entorno virtual..."
        $PYTHON_CMD -m venv venv
    fi
    
    # Activar entorno virtual
    source venv/bin/activate
    
    # Instalar dependencias
    if [[ -f "requirements.txt" ]]; then
        pip install --upgrade pip
        pip install -r requirements.txt
        print_success "Dependencias de Python instaladas"
    else
        print_warning "requirements.txt no encontrado, instalando dependencias básicas..."
        pip install --upgrade pip
        pip install tkinter pillow
    fi
    
    # Desactivar entorno virtual
    deactivate
}

# Función para lanzar la GUI
launch_gui() {
    print_status "Lanzando interfaz gráfica..."
    
    # Usar Python del sistema para tener acceso a todos los comandos instalados
    $PYTHON_CMD gui_converter.py
}

# Función principal
main() {
    echo "=========================================="
    echo "  Lanzador de la Interfaz Gráfica"
    echo "=========================================="
    echo
    
    # Verificar Python
    if ! check_python; then
        exit 1
    fi
    
    # Verificar tkinter
    if ! check_tkinter; then
        exit 1
    fi
    
    # Verificar pandoc
    if ! check_pandoc; then
        exit 1
    fi
    
    # Verificar extract_chmLib
    check_extract_chmlib
    
    # Verificar antiword
    check_antiword
    
    # Verificar convertidor
    check_converter
    
    # Instalar dependencias de Python
    install_python_deps
    
    # Lanzar GUI
    launch_gui
}

# Ejecutar función principal
main "$@"
