#!/usr/bin/env python3
"""
Script principal para compilar y ejecutar el proyecto EyeGestures
Sistema completo de seguimiento de mirada con múltiples versiones
"""

import os
import sys
import subprocess
import time
import cv2
import numpy as np
import pygame
from pathlib import Path

class EyeGesturesProject:
    def __init__(self):
        self.project_dir = Path(__file__).parent
        self.examples_dir = self.project_dir / "examples"
        self.eyegestures_dir = self.project_dir / "eyeGestures"
        
    def print_banner(self):
        """Mostrar banner del proyecto"""
        print("=" * 80)
        print("👁️  EYEGESTURES - EYE TRACKING SOFTWARE")
        print("=" * 80)
        print("Software de seguimiento de mirada de código abierto")
        print("Desarrollado por: NativeSensors")
        print("Usando cámaras nativas y teléfonos móviles")
        print("=" * 80)
    
    def check_dependencies(self):
        """Verificar dependencias necesarias"""
        print("\n🔍 Verificando dependencias...")
        
        required_packages = [
            'opencv-contrib-python', 'mediapipe', 'numpy', 'matplotlib',
            'scikit-learn', 'scipy', 'pygame', 'pynput', 'PyAutoGUI'
        ]
        
        missing_packages = []
        
        for package in required_packages:
            try:
                if package == 'opencv-contrib-python':
                    import cv2
                elif package == 'scikit-learn':
                    import sklearn
                else:
                    __import__(package)
                print(f"  ✅ {package}")
            except ImportError:
                print(f"  ❌ {package} - FALTANTE")
                missing_packages.append(package)
        
        if missing_packages:
            print(f"\n⚠️  Instalando paquetes faltantes: {', '.join(missing_packages)}")
            for package in missing_packages:
                try:
                    subprocess.run([sys.executable, '-m', 'pip', 'install', package], 
                                 check=True, capture_output=True)
                    print(f"  ✅ {package} instalado")
                except subprocess.CalledProcessError:
                    print(f"  ❌ Error instalando {package}")
                    return False
        
        print("✅ Todas las dependencias están disponibles")
        return True
    
    def show_project_info(self):
        """Mostrar información del proyecto"""
        print("\n📊 INFORMACIÓN DEL PROYECTO:")
        print("-" * 40)
        print("• Versiones disponibles: V1, V2, V3")
        print("• V1: Modelo basado en características (legacy)")
        print("• V2: Híbrido V1 + Machine Learning (estable)")
        print("• V3: Más rápido y pequeño (recomendado)")
        print("• Detección: MediaPipe + OpenCV")
        print("• Calibración: Automática con puntos aleatorios")
        print("• Salida: Coordenadas de pantalla en tiempo real")
        
        print("\n🎯 FUNCIONALIDADES:")
        print("• Seguimiento de mirada en tiempo real")
        print("• Calibración automática")
        print("• Detección de fijación")
        print("• Detección de movimientos sacádicos")
        print("• Interfaz visual con Pygame")
        print("• Control de cursor con la mirada")
    
    def run_example_v1(self):
        """Ejecutar ejemplo V1 (legacy)"""
        print("\n🔄 Ejecutando ejemplo V1 (Legacy)...")
        try:
            example_path = self.examples_dir / "legacy" / "simple_example.py"
            if example_path.exists():
                subprocess.run([sys.executable, str(example_path)], check=True)
            else:
                print("❌ Archivo de ejemplo V1 no encontrado")
        except subprocess.CalledProcessError as e:
            print(f"❌ Error ejecutando V1: {e}")
        except KeyboardInterrupt:
            print("\n⏹️  Ejemplo V1 interrumpido por el usuario")
    
    def run_example_v2(self):
        """Ejecutar ejemplo V2 (estable)"""
        print("\n🔄 Ejecutando ejemplo V2 (Estable)...")
        print("📋 Instrucciones:")
        print("   • Mantén tu cara visible en la cámara")
        print("   • Sigue los puntos de calibración azules")
        print("   • Presiona Ctrl+Q para salir")
        print("   • El círculo rojo/azul muestra dónde miras")
        
        try:
            example_path = self.examples_dir / "simple_example_v2.py"
            if example_path.exists():
                subprocess.run([sys.executable, str(example_path)], check=True)
            else:
                print("❌ Archivo de ejemplo V2 no encontrado")
        except subprocess.CalledProcessError as e:
            print(f"❌ Error ejecutando V2: {e}")
        except KeyboardInterrupt:
            print("\n⏹️  Ejemplo V2 interrumpido por el usuario")
    
    def run_example_v3(self):
        """Ejecutar ejemplo V3 (recomendado)"""
        print("\n🔄 Ejecutando ejemplo V3 (Recomendado)...")
        print("📋 Instrucciones:")
        print("   • Versión más rápida y eficiente")
        print("   • Calibración automática")
        print("   • Presiona Ctrl+Q para salir")
        
        try:
            example_path = self.examples_dir / "simple_example_v3.py"
            if example_path.exists():
                subprocess.run([sys.executable, str(example_path)], check=True)
            else:
                print("❌ Archivo de ejemplo V3 no encontrado")
        except subprocess.CalledProcessError as e:
            print(f"❌ Error ejecutando V3: {e}")
        except KeyboardInterrupt:
            print("\n⏹️  Ejemplo V3 interrumpido por el usuario")
    
    def create_custom_demo(self):
        """Crear demostración personalizada"""
        print("\n🛠️  Creando demostración personalizada...")
        
        demo_code = '''#!/usr/bin/env python3
"""
Demostración personalizada de EyeGestures
Versión simplificada para mostrar las capacidades
"""

import cv2
import numpy as np
import sys
import os

# Agregar el directorio del proyecto al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from eyeGestures.utils import VideoCapture
from eyeGestures import EyeGestures_v3

def main():
    print("👁️  DEMOSTRACIÓN PERSONALIZADA DE EYEGESTURES")
    print("=" * 50)
    
    # Inicializar el motor de gestos y captura de video
    gestures = EyeGestures_v3()
    cap = VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: No se pudo abrir la cámara")
        return
    
    print("✅ Cámara inicializada correctamente")
    print("📋 Instrucciones:")
    print("   • Mantén tu cara visible en la cámara")
    print("   • Mueve los ojos para ver el seguimiento")
    print("   • Presiona 'q' para salir")
    print("   • Presiona 's' para capturar pantalla")
    
    calibrate = True
    screen_width = 1920
    screen_height = 1080
    screenshot_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Voltear frame horizontalmente para efecto espejo
        frame = cv2.flip(frame, 1)
        
        # Procesar frame
        event, cevent = gestures.step(frame, calibrate, screen_width, screen_height, context="demo")
        
        # Mostrar información en pantalla
        cv2.putText(frame, "EyeGestures V3 - Demostracion", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        if event:
            # Dibujar punto de seguimiento
            cv2.circle(frame, (int(event.point[0]), int(event.point[1])), 10, (0, 0, 255), -1)
            
            # Mostrar coordenadas
            cv2.putText(frame, f"Gaze: ({event.point[0]:.0f}, {event.point[1]:.0f})", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, f"Fixation: {event.fixation}", 
                       (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            if hasattr(event, 'saccadess'):
                cv2.putText(frame, f"Saccades: {event.saccadess}", 
                           (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        if cevent:
            # Mostrar información de calibración
            cv2.putText(frame, f"Calibracion: {cevent.point}", 
                       (10, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            cv2.circle(frame, (int(cevent.point[0]), int(cevent.point[1])), 20, (255, 0, 0), 2)
        
        # Mostrar estado
        status = "Calibrando..." if calibrate else "Seguimiento activo"
        cv2.putText(frame, status, (10, frame.shape[0] - 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Mostrar frame
        cv2.imshow('EyeGestures - Demostracion Personalizada', frame)
        
        # Manejar teclas
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            screenshot_count += 1
            filename = f"eyegestures_screenshot_{screenshot_count}.jpg"
            cv2.imwrite(filename, frame)
            print(f"📸 Captura guardada: {filename}")
        elif key == ord('c'):
            calibrate = not calibrate
            print(f"🔄 Calibración: {'Activada' if calibrate else 'Desactivada'}")
    
    # Limpiar
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Demostración finalizada")

if __name__ == "__main__":
    main()
'''
        
        demo_path = self.project_dir / "demo_personalizada.py"
        with open(demo_path, 'w', encoding='utf-8') as f:
            f.write(demo_code)
        
        print(f"✅ Demostración personalizada creada: {demo_path}")
        return demo_path
    
    def run_custom_demo(self, demo_path):
        """Ejecutar demostración personalizada"""
        print("\n🎮 Ejecutando demostración personalizada...")
        try:
            subprocess.run([sys.executable, str(demo_path)], check=True)
        except subprocess.CalledProcessError as e:
            print(f"❌ Error ejecutando demostración: {e}")
        except KeyboardInterrupt:
            print("\n⏹️  Demostración interrumpida por el usuario")
    
    def show_menu(self):
        """Mostrar menú de opciones"""
        print("\n🎯 MENÚ DE OPCIONES:")
        print("1. Ejecutar ejemplo V1 (Legacy)")
        print("2. Ejecutar ejemplo V2 (Estable)")
        print("3. Ejecutar ejemplo V3 (Recomendado)")
        print("4. Crear y ejecutar demostración personalizada")
        print("5. Mostrar información del proyecto")
        print("6. Salir")
        
        while True:
            try:
                choice = input("\nSelecciona una opción (1-6): ").strip()
                
                if choice == '1':
                    self.run_example_v1()
                elif choice == '2':
                    self.run_example_v2()
                elif choice == '3':
                    self.run_example_v3()
                elif choice == '4':
                    demo_path = self.create_custom_demo()
                    self.run_custom_demo(demo_path)
                elif choice == '5':
                    self.show_project_info()
                elif choice == '6':
                    print("👋 ¡Hasta luego!")
                    break
                else:
                    print("❌ Opción inválida. Por favor selecciona 1-6.")
                    
            except KeyboardInterrupt:
                print("\n👋 ¡Hasta luego!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def run_complete_project(self):
        """Ejecutar proyecto completo"""
        self.print_banner()
        
        # Verificar dependencias
        if not self.check_dependencies():
            print("❌ Error en dependencias")
            return
        
        # Mostrar información
        self.show_project_info()
        
        # Mostrar menú
        self.show_menu()
        
        print("\n🎉 ¡PROYECTO EYEGESTURES COMPILADO Y LISTO!")
        print("=" * 80)

def main():
    project = EyeGesturesProject()
    project.run_complete_project()

if __name__ == "__main__":
    main()

