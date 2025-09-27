import os
import sys
import cv2
import pygame
import numpy as np
import csv
import time
from datetime import datetime

pygame.init()
pygame.font.init()

# Get the display dimensions
screen_info = pygame.display.Info()
screen_width = screen_info.current_w
screen_height = screen_info.current_h

# Set up the screen
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("EyeGestures v3 example")
font_size = 48
bold_font = pygame.font.Font(None, font_size)
bold_font.set_bold(True)  # Set the font to bold

dir_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(f'{dir_path}/..')

from eyeGestures.utils import VideoCapture
from eyeGestures import EyeGestures_v3

gestures = EyeGestures_v3()
cap = VideoCapture(0)

# Configuración para logging automático a CSV
csv_filename = f"eyegestures_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
csv_file = open(csv_filename, 'w', newline='', encoding='utf-8')
csv_writer = csv.writer(csv_file)

# Escribir encabezados del CSV
csv_writer.writerow([
    'timestamp', 'datetime', 'gaze_x', 'gaze_y', 'fixation', 'saccades', 
    'reaction_time', 'target_hit', 'target_name', 'calibration_mode',
    'algorithm', 'frame_number', 'velocity_x', 'velocity_y', 'distance_moved'
])

# Variables para tracking de tiempo de reacción
last_gaze_position = None
last_timestamp = None
reaction_start_time = None
target_hit_times = {}
frame_count = 0

def calculate_reaction_time(current_time, last_time):
    """Calcular tiempo de reacción en milisegundos"""
    if last_time is None:
        return 0
    return (current_time - last_time) * 1000

def calculate_velocity(current_pos, last_pos, time_diff):
    """Calcular velocidad del movimiento ocular"""
    if last_pos is None or time_diff == 0:
        return 0, 0
    velocity_x = (current_pos[0] - last_pos[0]) / time_diff
    velocity_y = (current_pos[1] - last_pos[1]) / time_diff
    return velocity_x, velocity_y

def calculate_distance_moved(current_pos, last_pos):
    """Calcular distancia movida en píxeles"""
    if last_pos is None:
        return 0
    return np.sqrt((current_pos[0] - last_pos[0])**2 + (current_pos[1] - last_pos[1])**2)

def check_target_hit(gaze_x, gaze_y, targets, screen_width, screen_height):
    """Verificar si la mirada está en algún target"""
    for target in targets:
        target_x = int(target[0] * screen_width)
        target_y = int(target[1] * screen_height)
        target_w = int(target[2] * screen_width)
        target_h = int(target[3] * screen_height)
        target_name = target[4]
        
        if (target_x <= gaze_x <= target_x + target_w and 
            target_y <= gaze_y <= target_y + target_h):
            return True, target_name
    return False, None

x = np.arange(0, 1.1, 0.2)
y = np.arange(0, 1.1, 0.2)

xx, yy = np.meshgrid(x, y)

targets = [
    (0.6,0.3,0.1,0.05,"target_1"),
    (0.8,0.6,0.15,0.1,"target_2"),
    (0.1,0.9,0.1,0.1,"target_3")
]

calibration_map = np.column_stack([xx.ravel(), yy.ravel()])
n_points = min(len(calibration_map),25)
np.random.shuffle(calibration_map)
gestures.uploadCalibrationMap(calibration_map,context="my_context")
gestures.setFixation(1.0)
# Initialize Pygame
# Set up colors
RED = (255, 0, 100)
BLUE = (100, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
BLANK = (0,0,0)
WHITE = (255, 255, 255)

clock = pygame.time.Clock()

# Main game loop
running = True
iterator = 0
prev_x = 0
prev_y = 0

print(f"📊 Iniciando logging automático a CSV: {csv_filename}")
print("📋 Datos que se guardarán:")
print("   • Coordenadas de la mirada (gaze_x, gaze_y)")
print("   • Tiempo de reacción (reaction_time)")
print("   • Detección de fijación (fixation)")
print("   • Movimientos sacádicos (saccades)")
print("   • Hits en targets (target_hit, target_name)")
print("   • Velocidad del movimiento (velocity_x, velocity_y)")
print("   • Distancia movida (distance_moved)")
print("   • Algoritmo utilizado (algorithm)")
print("   • Modo de calibración (calibration_mode)")

while running:
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q and pygame.key.get_mods() & pygame.KMOD_CTRL:
                running = False


    # Generate new random position for the cursor
    ret, frame = cap.read()
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # frame = np.rot90(frame)
    frame = np.flip(frame, axis=1)
    calibrate = (iterator <= n_points) # calibrate 25 points
    event, calibration = gestures.step(frame, calibrate, screen_width, screen_height, context="my_context")

    if event is None:
        continue

    # Incrementar contador de frames
    frame_count += 1
    
    # Obtener timestamp actual
    current_timestamp = time.time()
    current_datetime = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
    
    # Calcular métricas de movimiento
    current_gaze_pos = (event.point[0], event.point[1])
    reaction_time = calculate_reaction_time(current_timestamp, last_timestamp)
    velocity_x, velocity_y = calculate_velocity(current_gaze_pos, last_gaze_position, 
                                              current_timestamp - last_timestamp if last_timestamp else 0)
    distance_moved = calculate_distance_moved(current_gaze_pos, last_gaze_position)
    
    # Verificar hits en targets
    target_hit, target_name = check_target_hit(event.point[0], event.point[1], targets, screen_width, screen_height)
    
    # Registrar tiempo de reacción para targets
    if target_hit and target_name not in target_hit_times:
        target_hit_times[target_name] = current_timestamp
        reaction_start_time = current_timestamp
    elif not target_hit and target_name in target_hit_times:
        # Target perdido, resetear
        del target_hit_times[target_name]
    
    # Escribir datos al CSV
    csv_writer.writerow([
        current_timestamp,                    # timestamp
        current_datetime,                     # datetime
        event.point[0],                       # gaze_x
        event.point[1],                       # gaze_y
        event.fixation,                       # fixation
        event.saccades if hasattr(event, 'saccades') else False,  # saccades
        reaction_time,                        # reaction_time
        target_hit,                           # target_hit
        target_name if target_hit else "",    # target_name
        calibrate,                            # calibration_mode
        gestures.whichAlgorithm(context="my_context"),  # algorithm
        frame_count,                          # frame_number
        velocity_x,                           # velocity_x
        velocity_y,                           # velocity_y
        distance_moved                        # distance_moved
    ])
    
    # Actualizar variables para el siguiente frame
    last_gaze_position = current_gaze_pos
    last_timestamp = current_timestamp


    screen.fill((0, 0, 0))
    frame = pygame.surfarray.make_surface(frame)
    frame = pygame.transform.scale(frame, (400, 400))

    if event is not None or calibration is not None:
        # Display frame on Pygame screen
        screen.blit(
            pygame.surfarray.make_surface(
                np.rot90(event.sub_frame)
            ),
            (0, 0)
        )
        my_font = pygame.font.SysFont('Comic Sans MS', 30)
        text_surface = my_font.render(f'{event.fixation}', False, (0, 0, 0))
        screen.blit(text_surface, (0,0))
        if calibrate:
            if calibration.point[0] != prev_x or calibration.point[1] != prev_y:
                iterator += 1
                prev_x = calibration.point[0]
                prev_y = calibration.point[1]
            # pygame.draw.circle(screen, GREEN, fit_point, calibration_radius)
            pygame.draw.circle(screen, BLUE, calibration.point, calibration.acceptance_radius)
            text_surface = bold_font.render(f"{iterator}/{n_points}", True, WHITE)
            text_square = text_surface.get_rect(center=calibration.point)
            screen.blit(text_surface, text_square)
        else:
            pass
        if gestures.whichAlgorithm(context="my_context") == "Ridge":
            pygame.draw.circle(screen, RED, event.point, 50)
        if gestures.whichAlgorithm(context="my_context") == "LassoCV":
            pygame.draw.circle(screen, BLUE, event.point, 50)
        if event.saccades:
            pygame.draw.circle(screen, GREEN, event.point, 50)

        for target in targets:
            pygame.draw.rect(
                screen,
                RED,
                pygame.Rect(
                int(target[0] * screen_width),
                int(target[1] * screen_height),
                int(target[2] * screen_width),
                int(target[3] * screen_height),
            ))
            text_surface = my_font.render(f'{target[4]}', False, (0, 0, 0))
            screen.blit(text_surface, (int(target[0] * screen_width),int(target[1] * screen_height)))


        my_font = pygame.font.SysFont('Comic Sans MS', 30)
        text_surface = my_font.render(f'{gestures.whichAlgorithm(context="my_context")}', False, (0, 0, 0))
        screen.blit(text_surface, event.point)
        
        # Mostrar información de logging en pantalla
        info_font = pygame.font.SysFont('Arial', 20)
        
        # Información de logging
        logging_text = f"CSV: {csv_filename}"
        logging_surface = info_font.render(logging_text, True, WHITE)
        screen.blit(logging_surface, (10, screen_height - 100))
        
        # Información de métricas
        metrics_text = f"Frame: {frame_count} | Reaction: {reaction_time:.1f}ms | Velocity: {velocity_x:.1f},{velocity_y:.1f}"
        metrics_surface = info_font.render(metrics_text, True, WHITE)
        screen.blit(metrics_surface, (10, screen_height - 80))
        
        # Información de targets
        if target_hit:
            target_text = f"TARGET HIT: {target_name}"
            target_surface = info_font.render(target_text, True, GREEN)
            screen.blit(target_surface, (10, screen_height - 60))
        
        # Información de calibración
        calib_text = f"Calibracion: {iterator}/{n_points}" if calibrate else "Seguimiento activo"
        calib_surface = info_font.render(calib_text, True, YELLOW if calibrate else GREEN)
        screen.blit(calib_surface, (10, screen_height - 40))

    pygame.display.flip()

    # Cap the frame rate
    clock.tick(60)

# Cerrar archivo CSV y mostrar resumen
csv_file.close()

print(f"\n📊 Logging completado!")
print(f"📁 Archivo CSV guardado: {csv_filename}")
print(f"📈 Total de frames procesados: {frame_count}")
print(f"🎯 Targets detectados: {len(target_hit_times)}")
print(f"⏱️  Tiempo total de sesión: {time.time() - (last_timestamp - frame_count/60):.2f} segundos")

# Quit Pygame
pygame.quit()
