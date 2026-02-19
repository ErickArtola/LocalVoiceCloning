#!/usr/bin/env python3
"""
Local Voice Clone Studio — GUI
A native Mac app for generating speech audio using your cloned voice.
"""

import sys
import os
import subprocess
from pathlib import Path
from datetime import datetime

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QLineEdit, QFileDialog,
    QComboBox, QProgressBar, QGroupBox, QRadioButton, QButtonGroup,
    QSplitter, QStatusBar, QFrame, QMessageBox, QSizePolicy
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QIcon, QColor, QPalette, QDragEnterEvent, QDropEvent


# ─── Background worker thread ────────────────────────────────────────────────

class GenerationWorker(QThread):
    """Runs TTS generation in a background thread so the UI stays responsive."""

    progress_update = pyqtSignal(str)      # log messages
    chunk_progress  = pyqtSignal(int, int) # current chunk, total chunks
    finished        = pyqtSignal(str)      # output path on success
    error           = pyqtSignal(str)      # error message on failure

    def __init__(self, text, output_path, voice_path, language, model):
        super().__init__()
        self.text        = text
        self.output_path = output_path
        self.voice_path  = voice_path
        self.language    = language
        self.model       = model

    def run(self):
        try:
            self.progress_update.emit("Loading TTS model…")
            # Import here so the UI loads fast even before TTS is needed
            from TTS.api import TTS
            from pathlib import Path
            import tempfile

            tts = TTS(self.model, gpu=False)
            self.progress_update.emit("Model loaded.")

            # ── split text ──────────────────────────────────────────────────
            chunks = self._split_text(self.text)
            self.progress_update.emit(f"Split into {len(chunks)} chunk(s).")

            # ── generate per-chunk WAVs ──────────────────────────────────────
            tmp_dir = Path(self.output_path).parent / "_tmp_chunks"
            tmp_dir.mkdir(exist_ok=True)
            chunk_files = []

            for i, chunk in enumerate(chunks, 1):
                self.chunk_progress.emit(i, len(chunks))
                self.progress_update.emit(f"Generating chunk {i}/{len(chunks)}…")

                chunk_out = tmp_dir / f"chunk_{i:03d}.wav"
                if self.voice_path:
                    tts.tts_to_file(
                        text=chunk,
                        file_path=str(chunk_out),
                        speaker_wav=self.voice_path,
                        language=self.language,
                    )
                else:
                    tts.tts_to_file(
                        text=chunk,
                        file_path=str(chunk_out),
                        language=self.language,
                    )
                chunk_files.append(chunk_out)

            # ── concatenate ─────────────────────────────────────────────────
            self.progress_update.emit("Concatenating audio…")
            self._concatenate(chunk_files, self.output_path)

            # ── clean up ────────────────────────────────────────────────────
            for f in chunk_files:
                f.unlink(missing_ok=True)
            tmp_dir.rmdir()

            self.finished.emit(self.output_path)

        except Exception as exc:
            self.error.emit(str(exc))

    # ── helpers ─────────────────────────────────────────────────────────────

    def _split_text(self, text, max_length=500):
        paragraphs = text.split('\n\n')
        chunks, current = [], ""
        for para in paragraphs:
            if len(para) > max_length:
                sentences = para.replace('!', '.').replace('?', '.').split('.')
                for sentence in sentences:
                    sentence = sentence.strip()
                    if not sentence:
                        continue
                    if len(current) + len(sentence) < max_length:
                        current += sentence + ". "
                    else:
                        if current:
                            chunks.append(current.strip())
                        current = sentence + ". "
            else:
                if len(current) + len(para) < max_length:
                    current += para + "\n\n"
                else:
                    if current:
                        chunks.append(current.strip())
                    current = para + "\n\n"
        if current:
            chunks.append(current.strip())
        return chunks

    def _concatenate(self, chunk_files, output_path):
        try:
            from pydub import AudioSegment
            combined = AudioSegment.empty()
            for f in chunk_files:
                combined += AudioSegment.from_wav(str(f))
            combined.export(output_path, format="mp3", bitrate="128k")
        except ImportError:
            list_file = Path(output_path).parent / "_concat_list.txt"
            with open(list_file, 'w') as fh:
                for f in chunk_files:
                    fh.write(f"file '{f.absolute()}'\n")
            subprocess.run(
                ['ffmpeg', '-f', 'concat', '-safe', '0',
                 '-i', str(list_file), '-c:a', 'libmp3lame',
                 '-b:a', '128k', '-y', str(output_path)],
                check=True, capture_output=True
            )
            list_file.unlink(missing_ok=True)


# ─── Drag-and-drop text area ──────────────────────────────────────────────────

class DropTextEdit(QTextEdit):
    """Text editor that accepts dropped .txt / .md files."""

    file_dropped = pyqtSignal(str)  # emits file path

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if path.endswith(('.txt', '.md')):
                self.file_dropped.emit(path)
                return
        super().dropEvent(event)


# ─── Main window ─────────────────────────────────────────────────────────────

class MainWindow(QMainWindow):

    PROJECT_DIR = Path(__file__).parent

    def __init__(self):
        super().__init__()
        self.worker = None
        self._setup_window()
        self._build_ui()
        self._connect_signals()
        self._load_defaults()

    # ── window setup ─────────────────────────────────────────────────────────

    def _setup_window(self):
        self.setWindowTitle("Local Voice Clone Studio")
        self.setMinimumSize(820, 680)
        self.resize(960, 760)

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setSpacing(12)
        root.setContentsMargins(16, 14, 16, 10)

        # Title bar
        root.addWidget(self._make_title_bar())

        # Main content
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self._make_top_section())
        splitter.addWidget(self._make_bottom_section())
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        root.addWidget(splitter, 1)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

    def _make_title_bar(self):
        bar = QWidget()
        h = QHBoxLayout(bar)
        h.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Local Voice Clone Studio")
        title.setFont(QFont("SF Pro Display", 20, QFont.Weight.Bold))
        h.addWidget(title)
        h.addStretch()

        subtitle = QLabel("Powered by Coqui XTTS-v2")
        subtitle.setStyleSheet("color: gray; font-size: 12px;")
        h.addWidget(subtitle)
        return bar

    def _make_top_section(self):
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        layout.addWidget(self._make_voice_group(), 1)
        layout.addWidget(self._make_settings_group(), 1)

        return container

    def _make_voice_group(self):
        group = QGroupBox("Voice Profile")
        v = QVBoxLayout(group)

        # Voice file row
        h = QHBoxLayout()
        self.voice_path_edit = QLineEdit()
        self.voice_path_edit.setPlaceholderText("Select voice reference (.wav, 6-30 seconds)…")
        self.voice_path_edit.setReadOnly(True)
        h.addWidget(self.voice_path_edit)

        self.browse_voice_btn = QPushButton("Browse…")
        self.browse_voice_btn.setFixedWidth(80)
        h.addWidget(self.browse_voice_btn)
        v.addLayout(h)

        # Voice info label
        self.voice_info_label = QLabel("No voice reference selected")
        self.voice_info_label.setStyleSheet("color: gray; font-size: 12px;")
        v.addWidget(self.voice_info_label)

        # Preview button
        btn_row = QHBoxLayout()
        self.preview_voice_btn = QPushButton("▶  Preview Voice")
        self.preview_voice_btn.setEnabled(False)
        btn_row.addWidget(self.preview_voice_btn)
        btn_row.addStretch()
        v.addLayout(btn_row)

        self._preview_process = None  # tracks the running afplay process

        v.addStretch()
        return group

    def _make_settings_group(self):
        group = QGroupBox("Settings")
        form = QVBoxLayout(group)

        # Language
        lang_row = QHBoxLayout()
        lang_row.addWidget(QLabel("Language:"))
        self.language_combo = QComboBox()
        self.language_combo.addItems([
            "en — English", "es — Spanish", "fr — French",
            "de — German", "it — Italian", "pt — Portuguese",
            "zh-cn — Chinese", "ja — Japanese", "ko — Korean",
        ])
        lang_row.addWidget(self.language_combo, 1)
        form.addLayout(lang_row)

        # Output folder
        out_row = QHBoxLayout()
        out_row.addWidget(QLabel("Output folder:"))
        self.output_dir_edit = QLineEdit()
        self.output_dir_edit.setReadOnly(True)
        out_row.addWidget(self.output_dir_edit)
        self.browse_out_btn = QPushButton("…")
        self.browse_out_btn.setFixedWidth(32)
        out_row.addWidget(self.browse_out_btn)
        form.addLayout(out_row)

        # Output filename
        name_row = QHBoxLayout()
        name_row.addWidget(QLabel("Filename:"))
        self.output_name_edit = QLineEdit()
        self.output_name_edit.setPlaceholderText("output.mp3")
        name_row.addWidget(self.output_name_edit)
        form.addLayout(name_row)

        form.addStretch()
        return group

    def _make_bottom_section(self):
        container = QWidget()
        v = QVBoxLayout(container)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8)

        # Input group
        input_group = QGroupBox("Input Text")
        ig = QVBoxLayout(input_group)

        # Toolbar above text area
        toolbar = QHBoxLayout()
        self.load_file_btn = QPushButton("Open File…")
        self.clear_text_btn = QPushButton("Clear")
        self.char_count_label = QLabel("0 characters")
        self.char_count_label.setStyleSheet("color: gray; font-size: 12px;")
        toolbar.addWidget(self.load_file_btn)
        toolbar.addWidget(self.clear_text_btn)
        toolbar.addStretch()
        toolbar.addWidget(self.char_count_label)
        ig.addLayout(toolbar)

        # Text area
        self.text_edit = DropTextEdit()
        self.text_edit.setPlaceholderText(
            "Paste lecture text here, or drag & drop a .txt / .md file…"
        )
        self.text_edit.setFont(QFont("Menlo", 13))
        ig.addWidget(self.text_edit)

        v.addWidget(input_group, 1)

        # Generate row
        gen_row = QHBoxLayout()

        self.generate_btn = QPushButton("Generate Audio")
        self.generate_btn.setFixedHeight(40)
        self.generate_btn.setFont(QFont("SF Pro Text", 14, QFont.Weight.Medium))
        self.generate_btn.setStyleSheet(
            "QPushButton { background-color: #007AFF; color: white; border-radius: 8px; }"
            "QPushButton:hover { background-color: #0066DD; }"
            "QPushButton:disabled { background-color: #AAAAAA; }"
        )

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setFixedHeight(40)
        self.cancel_btn.setFixedWidth(80)
        self.cancel_btn.setEnabled(False)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.hide()

        gen_col = QVBoxLayout()
        gen_col.addWidget(self.progress_bar)
        gen_col.addLayout(self._hbox(self.generate_btn, self.cancel_btn))

        gen_row.addLayout(gen_col)
        v.addLayout(gen_row)

        # Log area
        log_group = QGroupBox("Log")
        lg = QVBoxLayout(log_group)
        self.log_edit = QTextEdit()
        self.log_edit.setReadOnly(True)
        self.log_edit.setFont(QFont("Menlo", 11))
        self.log_edit.setFixedHeight(100)
        self.log_edit.setStyleSheet("background: #1E1E1E; color: #D4D4D4;")
        lg.addWidget(self.log_edit)
        v.addWidget(log_group)

        return container

    @staticmethod
    def _hbox(*widgets):
        h = QHBoxLayout()
        for w in widgets:
            h.addWidget(w)
        return h

    # ── signal wiring ─────────────────────────────────────────────────────────

    def _connect_signals(self):
        self.browse_voice_btn.clicked.connect(self._browse_voice)
        self.preview_voice_btn.clicked.connect(self._preview_voice)
        self.browse_out_btn.clicked.connect(self._browse_output_dir)
        self.load_file_btn.clicked.connect(self._load_text_file)
        self.clear_text_btn.clicked.connect(self.text_edit.clear)
        self.generate_btn.clicked.connect(self._start_generation)
        self.cancel_btn.clicked.connect(self._cancel_generation)
        self.text_edit.textChanged.connect(self._update_char_count)
        self.text_edit.file_dropped.connect(self._load_text_from_path)

    # ── defaults ──────────────────────────────────────────────────────────────

    def _load_defaults(self):
        # Pre-fill output folder with project dir
        self.output_dir_edit.setText(str(self.PROJECT_DIR))

        # Auto-detect a voice reference in the project folder
        for candidate in ["utopia_wave.wav", "utopia.wav", "my_voice_v2.wav", "my_voice.wav"]:
            path = self.PROJECT_DIR / candidate
            if path.exists():
                self._set_voice_path(str(path))
                break

    # ── slots ─────────────────────────────────────────────────────────────────

    def _browse_voice(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Voice Reference",
            str(self.PROJECT_DIR),
            "WAV files (*.wav)"
        )
        if path:
            self._set_voice_path(path)

    def _set_voice_path(self, path):
        self.voice_path_edit.setText(path)
        self.preview_voice_btn.setEnabled(True)
        try:
            size_mb = Path(path).stat().st_size / 1_048_576
            self.voice_info_label.setText(
                f"{Path(path).name}  ·  {size_mb:.1f} MB"
            )
            self.voice_info_label.setStyleSheet("color: green; font-size: 12px;")
        except Exception:
            pass

    def _preview_voice(self):
        # If already playing, stop it
        if self._preview_process and self._preview_process.poll() is None:
            self._preview_process.terminate()
            self._preview_process = None
            self.preview_voice_btn.setText("▶  Preview Voice")
            return

        path = self.voice_path_edit.text()
        if path:
            self._preview_process = subprocess.Popen(["afplay", path])
            self.preview_voice_btn.setText("■  Stop Preview")

            # Poll until playback ends, then reset the button label
            self._preview_timer = QTimer(self)
            self._preview_timer.setInterval(200)
            self._preview_timer.timeout.connect(self._check_preview_done)
            self._preview_timer.start()

    def _check_preview_done(self):
        if self._preview_process and self._preview_process.poll() is not None:
            self._preview_timer.stop()
            self._preview_process = None
            self.preview_voice_btn.setText("▶  Preview Voice")

    def _browse_output_dir(self):
        folder = QFileDialog.getExistingDirectory(
            self, "Select Output Folder", str(self.PROJECT_DIR)
        )
        if folder:
            self.output_dir_edit.setText(folder)

    def _load_text_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Text File",
            str(self.PROJECT_DIR),
            "Text files (*.txt *.md);;All files (*)"
        )
        if path:
            self._load_text_from_path(path)

    def _load_text_from_path(self, path):
        try:
            text = Path(path).read_text(encoding='utf-8')
            self.text_edit.setPlainText(text)
            stem = Path(path).stem
            if not self.output_name_edit.text():
                self.output_name_edit.setText(f"{stem}.mp3")
            self._log(f"Loaded: {path}")
        except Exception as e:
            QMessageBox.warning(self, "Load Error", str(e))

    def _update_char_count(self):
        n = len(self.text_edit.toPlainText())
        self.char_count_label.setText(f"{n:,} characters")

    def _log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_edit.append(f"[{ts}] {msg}")

    # ── generation ────────────────────────────────────────────────────────────

    def _start_generation(self):
        text = self.text_edit.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "No Text", "Please enter or load text first.")
            return

        voice_path = self.voice_path_edit.text() or None

        out_dir  = self.output_dir_edit.text() or str(self.PROJECT_DIR)
        out_name = self.output_name_edit.text().strip() or "output.mp3"
        if not out_name.endswith(".mp3"):
            out_name += ".mp3"
        output_path = str(Path(out_dir) / out_name)

        lang_code = self.language_combo.currentText().split(" — ")[0]
        model = "tts_models/multilingual/multi-dataset/xtts_v2"

        # UI state
        self.generate_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setRange(0, 0)   # indeterminate spinner
        self.progress_bar.show()
        self.status_bar.showMessage("Generating…")
        self._log(f"Starting generation → {output_path}")

        self.worker = GenerationWorker(text, output_path, voice_path, lang_code, model)
        self.worker.progress_update.connect(self._on_progress_update)
        self.worker.chunk_progress.connect(self._on_chunk_progress)
        self.worker.finished.connect(self._on_generation_finished)
        self.worker.error.connect(self._on_generation_error)
        # OpenBLAS (used by numpy inside TTS) spawns many sub-threads that each
        # need deep stacks. The default QThread stack (512 KB) is too small and
        # causes a SIGBUS / stack overflow. 64 MB is enough headroom.
        self.worker.setStackSize(64 * 1024 * 1024)
        self.worker.start()

    def _cancel_generation(self):
        if self.worker and self.worker.isRunning():
            self.worker.terminate()
            self.worker.wait()
            self._log("Cancelled.")
            self._reset_ui()

    def _on_progress_update(self, msg):
        self._log(msg)
        self.status_bar.showMessage(msg)

    def _on_chunk_progress(self, current, total):
        self.progress_bar.setRange(0, total)
        self.progress_bar.setValue(current)

    def _on_generation_finished(self, output_path):
        self._log(f"Done! Saved to: {output_path}")
        self.status_bar.showMessage(f"Saved: {output_path}")
        self._reset_ui()

        reply = QMessageBox.question(
            self, "Generation Complete",
            f"Audio saved to:\n{output_path}\n\nPlay it now?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            subprocess.Popen(["afplay", output_path])

    def _on_generation_error(self, msg):
        self._log(f"ERROR: {msg}")
        self.status_bar.showMessage("Error — see log")
        self._reset_ui()
        QMessageBox.critical(self, "Generation Failed", msg)

    def _reset_ui(self):
        self.generate_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.progress_bar.setRange(0, 1)
        self.progress_bar.setValue(0)
        self.progress_bar.hide()


# ─── Entry point ─────────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Local Voice Clone Studio")
    app.setOrganizationName("LocalVoiceCloning")

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
