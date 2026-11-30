
import os
import threading
import customtkinter as ctk

from tkinter import filedialog, messagebox
from dotenv import load_dotenv
from google import genai
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.units import cm
from xml.sax.saxutils import escape


# ==========================================
# CONFIGURACION GENERAL
# ==========================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


# ==========================================
# APLICACION PRINCIPAL
# ==========================================

class AudioAI(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("AUDIO.AI - Resumidor Inteligente")
        self.geometry("1050x750")
        self.minsize(850, 650)

        self.configure(fg_color="#171B20")

        self.audio_path = None
        self.summary = ""

        self.create_interface()

    # ======================================
    # INTERFAZ GRAFICA
    # ======================================

    def create_interface(self):

        # ENCABEZADO

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.pack(fill="x", padx=35, pady=(25, 10))

        title = ctk.CTkLabel(
            header,
            text="AUDIO.AI",
            font=("Segoe UI", 34, "bold"),
            text_color="#FFFFFF"
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Resumidor inteligente de audio con Gemini AI",
            font=("Segoe UI", 16),
            text_color="#AAB2BD"
        )
        subtitle.pack(anchor="w", pady=(3, 0))

        # PANEL DE AUDIO

        audio_frame = ctk.CTkFrame(
            self,
            fg_color="#222831",
            corner_radius=15,
            border_width=1,
            border_color="#39434F"
        )
        audio_frame.pack(
            fill="x",
            padx=35,
            pady=15
        )

        ctk.CTkLabel(
            audio_frame,
            text="SELECCIONAR ARCHIVO DE AUDIO",
            font=("Segoe UI", 17, "bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w", padx=22, pady=(20, 10))

        self.file_label = ctk.CTkLabel(
            audio_frame,
            text="Todavía no seleccionaste ningún audio",
            font=("Segoe UI", 14),
            text_color="#AAB2BD"
        )
        self.file_label.pack(anchor="w", padx=22, pady=5)

        self.select_button = ctk.CTkButton(
            audio_frame,
            text="SELECCIONAR AUDIO",
            height=45,
            width=220,
            corner_radius=9,
            fg_color="#F59E0B",
            hover_color="#D97706",
            text_color="#171717",
            font=("Segoe UI", 15, "bold"),
            command=self.select_audio
        )
        self.select_button.pack(
            anchor="w",
            padx=22,
            pady=(10, 22)
        )

        # BOTON DE ANALISIS

        self.analyze_button = ctk.CTkButton(
            self,
            text="GENERAR RESUMEN CON GEMINI",
            height=52,
            corner_radius=10,
            fg_color="#16A36A",
            hover_color="#128452",
            text_color="#FFFFFF",
            font=("Segoe UI", 17, "bold"),
            command=self.start_analysis
        )
        self.analyze_button.pack(
            fill="x",
            padx=35,
            pady=(5, 15)
        )

        # ESTADO

        self.status_label = ctk.CTkLabel(
            self,
            text="Esperando archivo de audio...",
            font=("Segoe UI", 13),
            text_color="#AAB2BD"
        )
        self.status_label.pack(pady=5)

        self.progress = ctk.CTkProgressBar(
            self,
            height=8,
            progress_color="#16A36A",
            fg_color="#303943"
        )
        self.progress.pack(fill="x", padx=35, pady=5)
        self.progress.set(0)

        # PANEL DE RESULTADOS

        result_frame = ctk.CTkFrame(
            self,
            fg_color="#222831",
            corner_radius=15,
            border_width=1,
            border_color="#39434F"
        )
        result_frame.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=15
        )

        ctk.CTkLabel(
            result_frame,
            text="RESULTADO DEL ANALISIS",
            font=("Segoe UI", 18, "bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w", padx=20, pady=(18, 10))

        self.result_box = ctk.CTkTextbox(
            result_frame,
            font=("Segoe UI", 15),
            text_color="#FFFFFF",
            fg_color="#171B20",
            border_color="#39434F",
            border_width=1,
            corner_radius=9,
            wrap="word"
        )
        self.result_box.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 15)
        )

        self.result_box.insert(
            "1.0",
            "Aquí aparecerá el resumen generado por Gemini.\n\n"
            "El análisis incluirá:\n"
            "• Tema principal.\n"
            "• Ideas importantes.\n"
            "• Puntos destacados.\n"
            "• Conclusiones.\n"
            "• Resumen general."
        )

        # BOTONES DE EXPORTACION

        buttons_frame = ctk.CTkFrame(
            result_frame,
            fg_color="transparent"
        )
        buttons_frame.pack(
            fill="x",
            padx=20,
            pady=(0, 18)
        )

        self.pdf_button = ctk.CTkButton(
            buttons_frame,
            text="EXPORTAR PDF",
            height=42,
            fg_color="#E67E22",
            hover_color="#CA6815",
            text_color="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
            command=self.export_pdf
        )
        self.pdf_button.pack(
            side="left",
            expand=True,
            fill="x",
            padx=(0, 8)
        )

        self.txt_button = ctk.CTkButton(
            buttons_frame,
            text="EXPORTAR TXT",
            height=42,
            fg_color="#34495E",
            hover_color="#415B74",
            text_color="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
            command=self.export_txt
        )
        self.txt_button.pack(
            side="left",
            expand=True,
            fill="x",
            padx=(8, 0)
        )

    # ======================================
    # SELECCIONAR AUDIO
    # ======================================

    def select_audio(self):

        path = filedialog.askopenfilename(
            title="Seleccionar archivo de audio",
            filetypes=[
                (
                    "Archivos de audio",
                    "*.mp3 *.wav *.m4a *.aac *.flac *.ogg"
                ),
                ("Todos los archivos", "*.*")
            ]
        )

        if path:

            self.audio_path = path

            filename = os.path.basename(path)

            self.file_label.configure(
                text=f"Archivo seleccionado: {filename}",
                text_color="#36D399"
            )

            self.status_label.configure(
                text="Audio preparado para analizar.",
                text_color="#36D399"
            )

            self.summary = ""

    # ======================================
    # INICIAR ANALISIS
    # ======================================

    def start_analysis(self):

        if not self.audio_path:

            messagebox.showwarning(
                "Audio no seleccionado",
                "Primero seleccioná un archivo de audio."
            )
            return

        if not API_KEY or API_KEY == "PEGAR_AQUI_TU_API_KEY":

            messagebox.showerror(
                "API Key faltante",
                "Revisá el archivo .env y agregá tu API Key de Gemini."
            )
            return

        self.analyze_button.configure(
            state="disabled",
            text="ANALIZANDO AUDIO..."
        )

        self.select_button.configure(state="disabled")

        self.result_box.delete("1.0", "end")

        self.result_box.insert(
            "1.0",
            "Gemini está analizando tu audio.\n\n"
            "Esto puede tardar unos momentos..."
        )

        self.progress.configure(mode="indeterminate")
        self.progress.start()

        self.status_label.configure(
            text="Conectando con Gemini AI...",
            text_color="#F59E0B"
        )

        thread = threading.Thread(
            target=self.analyze_audio,
            daemon=True
        )

        thread.start()

    # ======================================
    # ANALISIS CON GEMINI
    # ======================================

    def analyze_audio(self):

        try:

            client = genai.Client(api_key=API_KEY)

            # Subir archivo a Gemini

            self.after(
                0,
                lambda: self.status_label.configure(
                    text="Subiendo archivo a Gemini..."
                )
            )

            audio_file = client.files.upload(
                file=self.audio_path
            )

            # Instrucciones para la IA

            prompt = """
            Actúa como un experto en análisis de audio.

            Escucha y analiza cuidadosamente el archivo proporcionado.

            Genera un informe completo en ESPAÑOL.

            Organiza el resultado utilizando exactamente estas secciones:

            1. TEMA PRINCIPAL
            Explica de qué trata el audio.

            2. RESUMEN GENERAL
            Explica el contenido de forma clara y ordenada.

            3. IDEAS PRINCIPALES
            Identifica las ideas y conceptos más importantes.

            4. PUNTOS DESTACADOS
            Enumera los datos, hechos y detalles relevantes.

            5. CONCLUSIONES
            Explica las conclusiones principales de la grabación.

            6. RESUMEN BREVE
            Resume todo el contenido en pocas líneas.

            IMPORTANTE:
            - No inventes información.
            - No agregues datos que no estén en el audio.
            - Si alguna parte no se entiende, indícalo.
            - Utiliza lenguaje sencillo y profesional.
            - No omitas información importante.
            """

            # Generar resumen

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[
                    audio_file,
                    prompt
                ]
            )

            result = response.text

            if not result:

                raise Exception(
                    "Gemini no devolvió ningún texto."
                )

            # Mostrar resultado

            self.after(
                0,
                lambda: self.show_result(result)
            )

        except Exception as error:

            error_message = str(error)

            self.after(
                0,
                lambda: self.show_error(error_message)
            )

    # ======================================
    # MOSTRAR RESULTADO
    # ======================================

    def show_result(self, result):

        self.progress.stop()
        self.progress.configure(mode="determinate")
        self.progress.set(1)

        self.summary = result

        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", result)

        self.status_label.configure(
            text="Análisis completado correctamente.",
            text_color="#36D399"
        )

        self.analyze_button.configure(
            state="normal",
            text="GENERAR NUEVO RESUMEN"
        )

        self.select_button.configure(state="normal")

        messagebox.showinfo(
            "Análisis terminado",
            "Gemini generó el resumen correctamente."
        )

    # ======================================
    # MOSTRAR ERRORES
    # ======================================

    def show_error(self, error):

        self.progress.stop()
        self.progress.configure(mode="determinate")
        self.progress.set(0)

        self.status_label.configure(
            text="No se pudo completar el análisis.",
            text_color="#F87171"
        )

        self.analyze_button.configure(
            state="normal",
            text="GENERAR RESUMEN CON GEMINI"
        )

        self.select_button.configure(state="normal")

        messagebox.showerror(
            "Error de análisis",
            f"No se pudo analizar el audio:\n\n{error}"
        )

    # ======================================
    # EXPORTAR TXT
    # ======================================

    def export_txt(self):

        result = self.result_box.get("1.0", "end").strip()

        if not result or not self.summary:

            messagebox.showwarning(
                "Sin resultados",
                "Primero tenés que generar un resumen."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivo de texto", "*.txt")],
            initialfile="resumen_audio.txt"
        )

        if path:

            with open(
                path,
                "w",
                encoding="utf-8"
            ) as file:

                file.write(result)

            messagebox.showinfo(
                "Exportación",
                "El archivo TXT se guardó correctamente."
            )

    # ======================================
    # EXPORTAR PDF
    # ======================================

    def export_pdf(self):

        result = self.result_box.get("1.0", "end").strip()

        if not result or not self.summary:

            messagebox.showwarning(
                "Sin resultados",
                "Primero tenés que generar un resumen."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Documento PDF", "*.pdf")],
            initialfile="resumen_audio.pdf"
        )

        if not path:
            return

        try:

            document = SimpleDocTemplate(
                path,
                pagesize=A4,
                rightMargin=2 * cm,
                leftMargin=2 * cm,
                topMargin=2 * cm,
                bottomMargin=2 * cm
            )

            styles = getSampleStyleSheet()

            title_style = styles["Title"]
            title_style.alignment = TA_CENTER

            body_style = styles["BodyText"]
            body_style.fontSize = 10
            body_style.leading = 16

            story = []

            story.append(
                Paragraph("AUDIO.AI", title_style)
            )

            story.append(Spacer(1, 20))

            story.append(
                Paragraph(
                    "RESUMEN INTELIGENTE DE AUDIO",
                    styles["Heading2"]
                )
            )

            story.append(Spacer(1, 15))

            for line in result.splitlines():

                if line.strip():

                    safe_line = escape(line)

                    if len(line) < 100 and (
                        line.strip()[0].isdigit()
                        or line.isupper()
                    ):

                        story.append(
                            Paragraph(
                                f"<b>{safe_line}</b>",
                                styles["Heading3"]
                            )
                        )

                    else:

                        story.append(
                            Paragraph(
                                safe_line,
                                body_style
                            )
                        )

                    story.append(Spacer(1, 7))

            document.build(story)

            messagebox.showinfo(
                "PDF generado",
                "El resumen PDF se guardó correctamente."
            )

        except Exception as error:

            messagebox.showerror(
                "Error PDF",
                str(error)
            )


# ==========================================
# EJECUTAR APLICACION
# ==========================================

if __name__ == "__main__":

    app = AudioAI()

    app.mainloop()
