#!/usr/bin/env python3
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
