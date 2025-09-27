import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import glob
from datetime import datetime

class EyeGesturesAnalyzer:
    def __init__(self, csv_file=None):
        self.csv_file = csv_file
        self.data = None
        
    def load_data(self, csv_file=None):
        """Cargar datos del CSV"""
        if csv_file:
            self.csv_file = csv_file
        elif not self.csv_file:
            # Buscar el archivo CSV más reciente
            csv_files = glob.glob("eyegestures_data_*.csv")
            if not csv_files:
                print("❌ No se encontraron archivos CSV de EyeGestures")
                return False
            self.csv_file = max(csv_files, key=os.path.getctime)
            print(f"📁 Usando archivo más reciente: {self.csv_file}")
        
        try:
            self.data = pd.read_csv(self.csv_file)
            print(f"✅ Datos cargados: {len(self.data)} registros")
            return True
        except Exception as e:
            print(f"❌ Error cargando datos: {e}")
            return False
    
    def analyze_gaze_transitions(self):
        """Analizar traslados de la mirada y tiempos de reacción específicos"""
        if self.data is None:
            print("❌ No hay datos cargados")
            return
        
        print("\n🔄 ANÁLISIS DE TRASLADOS DE LA MIRADA")
        print("=" * 60)
        print("   (Análisis de cuándo y cómo se mueven los ojos)")
        
        # Filtrar solo datos de seguimiento (no calibración)
        tracking_data = self.data[self.data['calibration_mode'] == False].copy()
        
        if len(tracking_data) == 0:
            print("❌ No hay datos de seguimiento para analizar")
            return
        
        # Calcular cambios significativos en la mirada
        threshold_distance = 50  # píxeles mínimo para considerar un traslado
        transitions = []
        
        for i in range(1, len(tracking_data)):
            prev_row = tracking_data.iloc[i-1]
            curr_row = tracking_data.iloc[i]
            
            distance = np.sqrt((curr_row['gaze_x'] - prev_row['gaze_x'])**2 + 
                             (curr_row['gaze_y'] - prev_row['gaze_y'])**2)
            
            if distance > threshold_distance:
                transitions.append({
                    'frame_start': prev_row['frame_number'],
                    'frame_end': curr_row['frame_number'],
                    'start_x': prev_row['gaze_x'],
                    'start_y': prev_row['gaze_y'],
                    'end_x': curr_row['gaze_x'],
                    'end_y': curr_row['gaze_y'],
                    'distance': distance,
                    'duration': curr_row['timestamp'] - prev_row['timestamp'],
                    'velocity': distance / (curr_row['timestamp'] - prev_row['timestamp']) if curr_row['timestamp'] != prev_row['timestamp'] else 0,
                    'reaction_time': curr_row['reaction_time']
                })
        
        print(f"📊 TRASLADOS DETECTADOS: {len(transitions)}")
        print(f"   (Movimientos de ojos significativos encontrados)")
        
        if len(transitions) > 0:
            # Estadísticas de traslados
            distances = [t['distance'] for t in transitions]
            durations = [t['duration'] * 1000 for t in transitions]  # convertir a ms
            velocities = [t['velocity'] for t in transitions]
            reaction_times = [t['reaction_time'] for t in transitions if t['reaction_time'] > 0]
            
            print(f"\n📏 DISTANCIAS DE TRASLADO")
            print(f"   (Qué tan lejos se mueven los ojos en la pantalla)")
            print(f"• Distancia promedio: {np.mean(distances):.0f} píxeles")
            print(f"• Distancia mínima: {np.min(distances):.0f} píxeles")
            print(f"• Distancia máxima: {np.max(distances):.0f} píxeles")
            print(f"• Variabilidad: {np.std(distances):.0f} píxeles")
            
            print(f"\n⏱️  DURACIÓN DE TRASLADOS")
            print(f"   (Cuánto tiempo tardan los ojos en moverse)")
            print(f"• Duración promedio: {np.mean(durations)/1000:.3f} segundos ({np.mean(durations):.0f} milisegundos)")
            print(f"• Duración mínima: {np.min(durations)/1000:.3f} segundos ({np.min(durations):.0f} milisegundos)")
            print(f"• Duración máxima: {np.max(durations)/1000:.3f} segundos ({np.max(durations):.0f} milisegundos)")
            
            print(f"\n🚀 VELOCIDAD DE TRASLADOS")
            print(f"   (Qué tan rápido se mueven los ojos)")
            print(f"• Velocidad promedio: {np.mean(velocities):.0f} píxeles por segundo")
            print(f"• Velocidad mínima: {np.min(velocities):.0f} píxeles por segundo")
            print(f"• Velocidad máxima: {np.max(velocities):.0f} píxeles por segundo")
            
            if len(reaction_times) > 0:
                print(f"\n⚡ TIEMPO DE REACCIÓN EN TRASLADOS")
                print(f"   (Cuánto tiempo tarda en reaccionar a un cambio)")
                print(f"• Tiempo promedio: {np.mean(reaction_times)/1000:.3f} segundos ({np.mean(reaction_times):.0f} milisegundos)")
                print(f"• Tiempo mínimo: {np.min(reaction_times)/1000:.3f} segundos ({np.min(reaction_times):.0f} milisegundos)")
                print(f"• Tiempo máximo: {np.max(reaction_times)/1000:.3f} segundos ({np.max(reaction_times):.0f} milisegundos)")
            
            return transitions
    
    def analyze_target_performance(self):
        """Analizar rendimiento específico en targets"""
        if self.data is None:
            return
        
        print(f"\n🎯 ANÁLISIS DE RENDIMIENTO EN TARGETS")
        print("=" * 50)
        
        target_data = self.data[self.data['target_hit'] == True]
        
        if len(target_data) == 0:
            print("❌ No se detectaron hits en targets")
            return
        
        # Agrupar por target
        targets = target_data['target_name'].unique()
        
        for target in targets:
            target_hits = target_data[target_data['target_name'] == target]
            print(f"\n🎯 TARGET: {target}")
            print(f"• Hits totales: {len(target_hits)}")
            
            if len(target_hits) > 1:
                # Calcular tiempo entre hits
                time_diffs = target_hits['timestamp'].diff().dropna() * 1000  # ms
                print(f"• Tiempo promedio entre hits: {time_diffs.mean()/1000:.2f} segundos ({time_diffs.mean():.0f} milisegundos)")
                print(f"• Tiempo mínimo entre hits: {time_diffs.min()/1000:.3f} segundos ({time_diffs.min():.0f} milisegundos)")
                print(f"• Tiempo máximo entre hits: {time_diffs.max()/1000:.1f} segundos ({time_diffs.max():.0f} milisegundos)")
            
            # Coordenadas promedio del target
            print(f"• Posición promedio: ({target_hits['gaze_x'].mean():.1f}, {target_hits['gaze_y'].mean():.1f})")
            print(f"• Rango X: {target_hits['gaze_x'].min():.1f} - {target_hits['gaze_x'].max():.1f}")
            print(f"• Rango Y: {target_hits['gaze_y'].min():.1f} - {target_hits['gaze_y'].max():.1f}")
    
    def show_basic_stats(self):
        """Mostrar estadísticas básicas"""
        if self.data is None:
            print("❌ No hay datos cargados")
            return
        
        print("\n📊 ESTADÍSTICAS BÁSICAS")
        print("=" * 50)
        
        # Información general
        print(f"• Total de registros: {len(self.data)}")
        print(f"• Duración de la sesión: {self.data['timestamp'].iloc[-1] - self.data['timestamp'].iloc[0]:.2f} segundos")
        print(f"• FPS promedio: {len(self.data) / (self.data['timestamp'].iloc[-1] - self.data['timestamp'].iloc[0]):.1f}")
        
        # Estadísticas de calibración
        calib_data = self.data[self.data['calibration_mode'] == True]
        tracking_data = self.data[self.data['calibration_mode'] == False]
        
        print(f"• Puntos de calibración: {len(calib_data)}")
        print(f"• Frames de seguimiento: {len(tracking_data)}")
        
        # Estadísticas de movimiento
        print(f"\n🎯 ESTADÍSTICAS DE MOVIMIENTO")
        print(f"• Coordenada X promedio: {self.data['gaze_x'].mean():.1f}")
        print(f"• Coordenada Y promedio: {self.data['gaze_y'].mean():.1f}")
        print(f"• Rango X: {self.data['gaze_x'].min():.1f} - {self.data['gaze_x'].max():.1f}")
        print(f"• Rango Y: {self.data['gaze_y'].min():.1f} - {self.data['gaze_y'].max():.1f}")
        
        # Tiempo de reacción
        reaction_times = self.data[self.data['reaction_time'] > 0]['reaction_time']
        if len(reaction_times) > 0:
            print(f"\n⏱️  TIEMPO DE REACCIÓN")
            print(f"• Tiempo promedio: {reaction_times.mean()/1000:.3f} segundos ({reaction_times.mean():.0f} milisegundos)")
            print(f"• Tiempo mínimo: {reaction_times.min()/1000:.3f} segundos ({reaction_times.min():.0f} milisegundos)")
            print(f"• Tiempo máximo: {reaction_times.max()/1000:.3f} segundos ({reaction_times.max():.0f} milisegundos)")
            print(f"• Variabilidad: {reaction_times.std()/1000:.3f} segundos ({reaction_times.std():.0f} milisegundos)")
        
        # Velocidad
        velocity_x = self.data['velocity_x'].abs()
        velocity_y = self.data['velocity_y'].abs()
        velocity_total = np.sqrt(velocity_x**2 + velocity_y**2)
        
        print(f"\n🚀 VELOCIDAD DE MOVIMIENTO")
        print(f"• Velocidad X promedio: {velocity_x.mean():.1f} px/s")
        print(f"• Velocidad Y promedio: {velocity_y.mean():.1f} px/s")
        print(f"• Velocidad total promedio: {velocity_total.mean():.1f} px/s")
        print(f"• Velocidad máxima: {velocity_total.max():.1f} px/s")
        
        # Fijación
        fixation_data = self.data[self.data['fixation'] > 0]
        print(f"\n👁️  FIJACIÓN")
        print(f"• Frames con fijación: {len(fixation_data)} ({len(fixation_data)/len(self.data)*100:.1f}%)")
        print(f"• Valor promedio de fijación: {self.data['fixation'].mean():.3f}")
        
        # Movimientos sacádicos
        saccades_data = self.data[self.data['saccades'] == True]
        print(f"\n🔄 MOVIMIENTOS SACÁDICOS")
        print(f"• Frames con sacadas: {len(saccades_data)} ({len(saccades_data)/len(self.data)*100:.1f}%)")
        
        # Targets
        target_hits = self.data[self.data['target_hit'] == True]
        print(f"\n🎯 TARGETS")
        print(f"• Hits en targets: {len(target_hits)}")
        if len(target_hits) > 0:
            print(f"• Targets únicos: {target_hits['target_name'].nunique()}")
            print(f"• Targets detectados: {target_hits['target_name'].value_counts().to_dict()}")
    
    def show_algorithm_stats(self):
        """Mostrar estadísticas por algoritmo"""
        if self.data is None:
            return
        
        print(f"\n🤖 ESTADÍSTICAS POR ALGORITMO")
        print("=" * 50)
        
        algorithms = self.data['algorithm'].value_counts()
        for algo, count in algorithms.items():
            percentage = count / len(self.data) * 100
            print(f"• {algo}: {count} frames ({percentage:.1f}%)")
    
    def create_visualizations(self):
        """Crear visualizaciones de los datos"""
        if self.data is None:
            return
        
        print(f"\n📈 Creando visualizaciones...")
        
        # Crear figura con subplots (1 fila, 3 columnas)
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        fig.suptitle('Análisis de Datos de EyeGestures', fontsize=16, fontweight='bold')
        
        # 1. Trayectoria de la mirada
        axes[0].plot(self.data['gaze_x'], self.data['gaze_y'], alpha=0.6, linewidth=0.5)
        axes[0].scatter(self.data['gaze_x'].iloc[0], self.data['gaze_y'].iloc[0], 
                       color='green', s=100, label='Inicio', zorder=5)
        axes[0].scatter(self.data['gaze_x'].iloc[-1], self.data['gaze_y'].iloc[-1], 
                       color='red', s=100, label='Fin', zorder=5)
        axes[0].set_title('Trayectoria de la Mirada')
        axes[0].set_xlabel('X (píxeles)')
        axes[0].set_ylabel('Y (píxeles)')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # 2. Tiempo de reacción a lo largo del tiempo
        time_seconds = (self.data['timestamp'] - self.data['timestamp'].iloc[0]) / 1000
        axes[1].plot(time_seconds, self.data['reaction_time'], alpha=0.7)
        axes[1].set_title('Tiempo de Reacción')
        axes[1].set_xlabel('Tiempo (segundos)')
        axes[1].set_ylabel('Tiempo de Reacción (ms)')
        axes[1].grid(True, alpha=0.3)
        
        # 3. Velocidad del movimiento
        velocity_total = np.sqrt(self.data['velocity_x']**2 + self.data['velocity_y']**2)
        axes[2].plot(time_seconds, velocity_total, alpha=0.7, color='orange')
        axes[2].set_title('Velocidad del Movimiento')
        axes[2].set_xlabel('Tiempo (segundos)')
        axes[2].set_ylabel('Velocidad (px/s)')
        axes[2].grid(True, alpha=0.3)
        
        # Ajustar el diseño para evitar solapamiento
        plt.tight_layout()
        fig.subplots_adjust(top=0.85)  # Ajustar el título superior
        
        # Guardar gráfico
        plot_filename = f"eyegestures_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        plt.savefig(plot_filename, dpi=300, bbox_inches='tight')
        print(f"📊 Gráfico guardado: {plot_filename}")
        
        plt.show()
    
    def export_summary(self):
        """Exportar resumen a archivo de texto"""
        if self.data is None:
            return
        
        summary_filename = f"eyegestures_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        with open(summary_filename, 'w', encoding='utf-8') as f:
            f.write("ANÁLISIS DE DATOS EYEGESTURES\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Archivo analizado: {self.csv_file}\n")
            f.write(f"Fecha de análisis: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Estadísticas básicas
            f.write("ESTADÍSTICAS BÁSICAS\n")
            f.write("-" * 30 + "\n")
            f.write(f"Total de registros: {len(self.data)}\n")
            f.write(f"Duración: {self.data['timestamp'].iloc[-1] - self.data['timestamp'].iloc[0]:.2f} segundos\n")
            f.write(f"FPS promedio: {len(self.data) / (self.data['timestamp'].iloc[-1] - self.data['timestamp'].iloc[0]):.1f}\n\n")
            
            # Tiempo de reacción
            reaction_times = self.data[self.data['reaction_time'] > 0]['reaction_time']
            if len(reaction_times) > 0:
                f.write("TIEMPO DE REACCIÓN\n")
                f.write("-" * 30 + "\n")
                f.write(f"Promedio: {reaction_times.mean():.1f} ms\n")
                f.write(f"Mínimo: {reaction_times.min():.1f} ms\n")
                f.write(f"Máximo: {reaction_times.max():.1f} ms\n")
                f.write(f"Desviación estándar: {reaction_times.std():.1f} ms\n\n")
            
            # Targets
            target_hits = self.data[self.data['target_hit'] == True]
            f.write("TARGETS\n")
            f.write("-" * 30 + "\n")
            f.write(f"Hits totales: {len(target_hits)}\n")
            if len(target_hits) > 0:
                f.write(f"Targets únicos: {target_hits['target_name'].nunique()}\n")
                for target, count in target_hits['target_name'].value_counts().items():
                    f.write(f"  {target}: {count} hits\n")
        
        print(f"📄 Resumen guardado: {summary_filename}")
    
    def run_analysis(self):
        """Ejecutar análisis completo"""
        print("🔍 ANÁLISIS AVANZADO DE DATOS EYEGESTURES")
        print("=" * 60)
        
        if not self.load_data():
            return
        
        # Análisis básico
        self.show_basic_stats()
        self.show_algorithm_stats()
        
        # Análisis específico de traslados
        transitions = self.analyze_gaze_transitions()
        
        # Análisis de rendimiento en targets
        self.analyze_target_performance()
        
        # Crear visualizaciones
        self.create_visualizations()
        
        # Exportar resumen
        self.export_summary()
        
        # Exportar datos de traslados si existen
        if transitions:
            self.export_transitions_data(transitions)
        
        print(f"\n✅ Análisis completado!")
        print(f"📁 Archivos generados:")
        print(f"   • Gráfico de análisis: eyegestures_analysis_*.png")
        print(f"   • Resumen de texto: eyegestures_summary_*.txt")
        if transitions:
            print(f"   • Datos de traslados: eyegestures_transitions_*.csv")
    
    def export_transitions_data(self, transitions):
        """Exportar datos de traslados a CSV"""
        if not transitions:
            return
        
        transitions_filename = f"eyegestures_transitions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        import csv
        with open(transitions_filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'frame_start', 'frame_end', 'start_x', 'start_y', 'end_x', 'end_y',
                'distance', 'duration_ms', 'velocity', 'reaction_time'
            ])
            
            for t in transitions:
                writer.writerow([
                    t['frame_start'], t['frame_end'], t['start_x'], t['start_y'],
                    t['end_x'], t['end_y'], t['distance'], t['duration'] * 1000,
                    t['velocity'], t['reaction_time']
                ])
        
        print(f"📊 Datos de traslados guardados: {transitions_filename}")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Analizar datos de EyeGestures')
    parser.add_argument('--csv', help='Archivo CSV específico a analizar')
    
    args = parser.parse_args()
    
    analyzer = EyeGesturesAnalyzer(args.csv)
    analyzer.run_analysis()

if __name__ == "__main__":
    main()