import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import os

class AudioReplacerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Reemplazar Audio en Vídeo")
        self.root.geometry("500x300")
        
        self.video_path = None
        self.audio_path = None
        
        # Etiquetas y botones
        self.lbl_video = tk.Label(root, text="Ningún vídeo seleccionado", wraplength=400, fg="red")
        self.lbl_video.pack(pady=10)
        
        self.btn_video = tk.Button(root, text="1. Seleccionar Vídeo", command=self.select_video, width=25)
        self.btn_video.pack(pady=5)
        
        self.lbl_audio = tk.Label(root, text="Ningún audio seleccionado", wraplength=400, fg="red")
        self.lbl_audio.pack(pady=10)
        
        self.btn_audio = tk.Button(root, text="2. Seleccionar Audio", command=self.select_audio, width=25)
        self.btn_audio.pack(pady=5)
        
        self.btn_process = tk.Button(root, text="3. Procesar y Guardar", command=self.process_video, state=tk.DISABLED, width=25, bg="lightgreen")
        self.btn_process.pack(pady=30)
        
    def select_video(self):
        filepath = filedialog.askopenfilename(
            title="Seleccionar Vídeo",
            filetypes=[("Archivos de Vídeo", "*.mp4 *.avi *.mkv *.mov"), ("Todos los archivos", "*.*")]
        )
        if filepath:
            self.video_path = filepath
            self.lbl_video.config(text=f"Vídeo: {os.path.basename(filepath)}", fg="green")
            self.check_ready()
            
    def select_audio(self):
        filepath = filedialog.askopenfilename(
            title="Seleccionar Audio",
            filetypes=[("Archivos de Audio", "*.mp3 *.wav *.aac *.m4a"), ("Todos los archivos", "*.*")]
        )
        if filepath:
            self.audio_path = filepath
            self.lbl_audio.config(text=f"Audio: {os.path.basename(filepath)}", fg="green")
            self.check_ready()
            
    def check_ready(self):
        if self.video_path and self.audio_path:
            self.btn_process.config(state=tk.NORMAL)
            
    def process_video(self):
        if not self.video_path or not self.audio_path:
            return
            
        output_path = filedialog.asksaveasfilename(
            title="Guardar Vídeo Final Como",
            defaultextension=".mp4",
            filetypes=[("Archivo MP4", "*.mp4")]
        )
        
        if not output_path:
            return
            
        # Comando de FFmpeg para extraer el video del primero, el audio del segundo y juntarlos
        cmd = [
            "ffmpeg",
            "-y",               # Sobrescribir archivo de salida si ya existe
            "-i", self.video_path,
            "-i", self.audio_path,
            "-c:v", "copy",     # Copiar el stream de video original sin recomprimir (muy rápido)
            "-c:a", "aac",      # Codificar el nuevo audio en AAC (ideal para formato MP4)
            "-map", "0:v:0",    # Coger el primer stream de video del primer archivo
            "-map", "1:a:0",    # Coger el primer stream de audio del segundo archivo
            "-shortest",        # Recortar el resultado a la duración del archivo más corto de los dos
            output_path
        ]
        
        try:
            # Mostrar que el programa está trabajando
            self.root.config(cursor="wait")
            self.root.update()
            
            # Ejecutar FFmpeg
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
            
            if result.returncode == 0:
                messagebox.showinfo("Éxito", "El vídeo se ha procesado y guardado correctamente.")
            else:
                messagebox.showerror("Error de FFmpeg", f"Ocurrió un error al procesar el vídeo:\n\n{result.stderr[-500:]}") # Mostrar últimas 500 letras del error
                
        except FileNotFoundError:
            messagebox.showerror("Error Crítico", "No se encontró el ejecutable 'ffmpeg'.\n\nAsegúrate de que FFmpeg está instalado en tu sistema y añadido a la variable de entorno PATH.")
        except Exception as e:
            messagebox.showerror("Error Inesperado", f"Ocurrió un error:\n{str(e)}")
        finally:
            # Restaurar el cursor
            self.root.config(cursor="")
            self.root.update()

if __name__ == "__main__":
    root = tk.Tk()
    app = AudioReplacerApp(root)
    root.mainloop()
