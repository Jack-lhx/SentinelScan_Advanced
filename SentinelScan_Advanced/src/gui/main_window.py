from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTextEdit, QTableWidget, QTableWidgetItem, 
                             QPushButton, QLabel, QLineEdit, QHeaderView, QSplitter,
                             QFileDialog, QMessageBox, QTabWidget, QComboBox, QFrame)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QTextDocument, QColor
from PyQt6.QtPrintSupport import QPrinter
import time
import os
from src.core.scanner import ScanWorker
from src.ai.engines.dual_engine import DualAIEngine, AIStreamWorker, POCVerifier
from src.i18n.manager import LanguageManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # Load Language Manager
        self.lang_manager = LanguageManager()
        
        self.setWindowTitle(self.tr("app_title"))
        self.resize(1400, 900)
        
        self.ai_engine = DualAIEngine()
        self.scan_worker = None
        self.stream_worker = None
        self.poc_worker = None
        self.current_result_data = None
        
        self.init_ui()
        self.apply_styles()

    def tr(self, key):
        return self.lang_manager.tr(key)

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # --- Top Bar: Input & Settings ---
        top_bar = QHBoxLayout()
        
        # Language Switcher
        self.lang_combo = QComboBox()
        self.lang_combo.addItem("English", "en")
        self.lang_combo.addItem("简体中文", "zh_cn")
        self.lang_combo.currentIndexChanged.connect(self.change_language)
        top_bar.addWidget(QLabel(self.tr("lang_switch") + ":"))
        top_bar.addWidget(self.lang_combo)
        
        top_bar.addStretch()
        
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("http://target.com")
        self.scan_btn = QPushButton(self.tr("scan_btn"))
        self.scan_btn.clicked.connect(self.start_scan)
        
        self.export_btn = QPushButton(self.tr("export_btn"))
        self.export_btn.clicked.connect(self.export_report)
        self.export_btn.setEnabled(False)

        top_bar.addWidget(QLabel(self.tr("target_label")))
        top_bar.addWidget(self.url_input)
        top_bar.addWidget(self.scan_btn)
        top_bar.addWidget(self.export_btn)
        
        main_layout.addLayout(top_bar)

        # --- Main Content: Splitter ---
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left Panel: Console and Results
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        # Result Table
        left_layout.addWidget(QLabel(f"<b>{self.tr('results_title')}</b>"))
        self.result_table = QTableWidget()
        self.result_table.setColumnCount(5)
        self.update_table_headers()
        self.result_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.result_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.result_table.itemClicked.connect(self.on_result_selected)
        left_layout.addWidget(self.result_table)
        
        # Console
        left_layout.addWidget(QLabel(f"<b>{self.tr('console_title')}</b>"))
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setMaximumHeight(200)
        left_layout.addWidget(self.console)
        
        splitter.addWidget(left_widget)

        # Right Panel: Dual AI Interface
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.addWidget(QLabel(f"<b>{self.tr('ai_panel_title')}</b>"))
        
        self.ai_tabs = QTabWidget()
        
        # Tab 1: Mitigation (Defense)
        self.defense_tab = QWidget()
        defense_layout = QVBoxLayout(self.defense_tab)
        self.defense_text = QTextEdit()
        self.defense_text.setReadOnly(True)
        self.defense_input = QLineEdit()
        self.defense_input.setPlaceholderText("Ask the Mitigation Expert...")
        self.defense_input.returnPressed.connect(lambda: self.send_chat("defense"))
        defense_layout.addWidget(self.defense_text)
        defense_layout.addWidget(self.defense_input)
        
        # Tab 2: Offensive (Attack)
        self.offense_tab = QWidget()
        offense_layout = QVBoxLayout(self.offense_tab)
        self.offense_list = QTextEdit() # Simplified as text for now, could be a list widget
        self.offense_list.setReadOnly(True)
        self.offense_input = QLineEdit()
        self.offense_input.setPlaceholderText("Ask the Offensive Matrix...")
        self.offense_input.returnPressed.connect(lambda: self.send_chat("offense"))
        
        # POC Verification Area
        self.poc_frame = QFrame()
        poc_layout = QVBoxLayout(self.poc_frame)
        self.verify_btn = QPushButton(self.tr("verify_btn"))
        self.verify_btn.clicked.connect(self.verify_poc)
        self.verify_btn.setEnabled(False)
        self.poc_status = QLabel(self.tr("status_idle"))
        poc_layout.addWidget(self.verify_btn)
        poc_layout.addWidget(self.poc_status)
        
        offense_layout.addWidget(self.offense_list)
        offense_layout.addWidget(self.poc_frame)
        offense_layout.addWidget(self.offense_input)
        
        self.ai_tabs.addTab(self.defense_tab, self.tr("tab_defense"))
        self.ai_tabs.addTab(self.offense_tab, self.tr("tab_offense"))
        
        right_layout.addWidget(self.ai_tabs)
        splitter.addWidget(right_widget)
        
        # Set splitter ratio (65% left, 35% right)
        splitter.setSizes([900, 500])
        
        main_layout.addWidget(splitter)

    def apply_styles(self):
        # Load Cyberpunk QSS
        qss_path = os.path.join(os.getcwd(), "SentinelScan_Advanced", "src", "gui", "styles", "cyberpunk.qss")
        if not os.path.exists(qss_path):
             # Fallback
             qss_path = "src/gui/styles/cyberpunk.qss"
             
        try:
            with open(qss_path, "r") as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            self.log_message(f"[Warning] Failed to load style: {e}")

    def update_ui_text(self):
        self.setWindowTitle(self.tr("app_title"))
        self.scan_btn.setText(self.tr("scan_btn"))
        self.export_btn.setText(self.tr("export_btn"))
        self.ai_tabs.setTabText(0, self.tr("tab_defense"))
        self.ai_tabs.setTabText(1, self.tr("tab_offense"))
        self.verify_btn.setText(self.tr("verify_btn"))
        self.update_table_headers()

    def update_table_headers(self):
        headers = [
            self.tr("col_url"), self.tr("col_param"), 
            self.tr("col_type"), self.tr("col_waf"), 
            self.tr("col_payload")
        ]
        self.result_table.setHorizontalHeaderLabels(headers)

    def change_language(self, index):
        lang_code = self.lang_combo.itemData(index)
        self.lang_manager.load_language(lang_code)
        self.update_ui_text()

    def log_message(self, message):
        self.console.append(message)
        sb = self.console.verticalScrollBar()
        sb.setValue(sb.maximum())

    def start_scan(self):
        url = self.url_input.text()
        if not url:
            self.log_message("[Error] Please enter a valid URL.")
            return

        self.scan_btn.setEnabled(False)
        self.result_table.setRowCount(0)
        self.defense_text.clear()
        self.offense_list.clear()
        
        self.scan_worker = ScanWorker(url)
        self.scan_worker.log_signal.connect(self.log_message)
        self.scan_worker.result_signal.connect(self.add_result)
        self.scan_worker.finished_signal.connect(self.scan_finished)
        self.scan_worker.start()

    def scan_finished(self):
        self.scan_btn.setEnabled(True)
        self.export_btn.setEnabled(True)
        self.log_message(f"[Info] {self.tr('status_finished')}")

    def add_result(self, result):
        row = self.result_table.rowCount()
        self.result_table.insertRow(row)
        
        self.result_table.setItem(row, 0, QTableWidgetItem(result.url))
        self.result_table.setItem(row, 1, QTableWidgetItem(result.parameter))
        self.result_table.setItem(row, 2, QTableWidgetItem(result.reflection_type))
        self.result_table.setItem(row, 3, QTableWidgetItem(result.waf_status))
        self.result_table.setItem(row, 4, QTableWidgetItem(result.payload_used))
        
        self.result_table.item(row, 0).setData(Qt.ItemDataRole.UserRole, result)

    def on_result_selected(self, item):
        row = item.row()
        result_item = self.result_table.item(row, 0)
        result_data = result_item.data(Qt.ItemDataRole.UserRole)
        
        if result_data:
            self.current_result_data = result_data
            self.verify_btn.setEnabled(True)
            
            # Defense Tab: Generate Analysis
            self.defense_text.setText(self.tr("ai_analyzing"))
            mitigation_text = self.ai_engine.generate_mitigation_analysis(result_data)
            self.stream_text(self.defense_text, mitigation_text)
            
            # Offense Tab: Generate POCs
            self.offense_list.setText(self.tr("ai_analyzing"))
            pocs = self.ai_engine.generate_offensive_pocs(result_data)
            
            # Format POCs for display
            poc_text = "--- ⚔️ OFFENSIVE MATRIX ---\n\n"
            for i, poc in enumerate(pocs):
                poc_text += f"[{i+1}] {poc['name']}\nPayload: {poc['payload']}\n\n"
            
            # Streaming effect for POCs too
            # Ideally we would use separate workers, but for demo we chain or just set
            self.offense_list.setText(poc_text)

    def stream_text(self, widget, full_text):
        widget.clear()
        self.stream_worker = AIStreamWorker(full_text)
        self.stream_worker.stream_signal.connect(lambda chunk, done: self.append_stream_chunk(widget, chunk, done))
        self.stream_worker.start()

    def append_stream_chunk(self, widget, chunk, done):
        cursor = widget.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        cursor.insertText(chunk)
        widget.setTextCursor(cursor)
        if done:
            pass

    def send_chat(self, mode):
        if not self.current_result_data:
            return
            
        if mode == "defense":
            user_input = self.defense_input
            display_widget = self.defense_text
        else:
            user_input = self.offense_input
            display_widget = self.offense_list
            
        query = user_input.text()
        if not query:
            return
            
        display_widget.append(f"\n> User: {query}\n")
        user_input.clear()
        
        response = self.ai_engine.chat_response(mode, query, self.current_result_data)
        display_widget.append(f"> AI: {response}\n")

    def verify_poc(self):
        if not self.current_result_data:
            return
            
        self.poc_status.setText("Verifying Payload...")
        self.verify_btn.setEnabled(False)
        
        # Use the primary payload for verification demo
        payload = self.current_result_data.payload_used
        url = self.current_result_data.url
        
        self.poc_worker = POCVerifier(url, payload)
        self.poc_worker.result_signal.connect(self.on_verify_finished)
        self.poc_worker.start()

    def on_verify_finished(self, msg, success):
        self.verify_btn.setEnabled(True)
        self.poc_status.setText(msg)
        if success:
            self.poc_status.setStyleSheet("color: #39FF14; font-weight: bold;")
        else:
            self.poc_status.setStyleSheet("color: red; font-weight: bold;")

    def export_report(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Export Report", "", "Markdown Files (*.md);;PDF Files (*.pdf)")
        if not filename:
            return
            
        if filename.endswith(".md"):
            self.export_markdown(filename)
        elif filename.endswith(".pdf"):
            self.export_pdf(filename)
            
    def export_markdown(self, filename):
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(f"# SentinelScan Advanced Report\n\n")
                f.write(f"**Target:** {self.url_input.text()}\n\n")
                f.write(f"**Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write("## Vulnerabilities Found\n\n")
                
                rows = self.result_table.rowCount()
                if rows == 0:
                    f.write("_No vulnerabilities detected._\n")
                    
                for i in range(rows):
                    result = self.result_table.item(i, 0).data(Qt.ItemDataRole.UserRole)
                    
                    f.write(f"### {i+1}. Parameter: `{result.parameter}`\n")
                    f.write(f"- **URL**: `{result.url}`\n")
                    f.write(f"- **Reflection Type**: {result.reflection_type}\n")
                    f.write(f"- **WAF Status**: {result.waf_status}\n")
                    f.write(f"- **Payload Used**: `{result.payload_used}`\n\n")
                    
                    if result.ai_analysis:
                        f.write("#### AI Diagnosis & Mitigation\n")
                        f.write(result.ai_analysis + "\n\n")
                    else:
                        f.write("> AI Analysis not generated for this item.\n\n")
                    
                    f.write("---\n\n")
                    
            QMessageBox.information(self, "Success", f"Report exported to {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export report: {str(e)}")

    def export_pdf(self, filename):
        try:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(filename)
            
            document = QTextDocument()
            
            # Build HTML for PDF
            html = f"<h1>SentinelScan Advanced Report</h1>"
            html += f"<p><b>Target:</b> {self.url_input.text()}</p>"
            html += f"<p><b>Date:</b> {time.strftime('%Y-%m-%d %H:%M:%S')}</p>"
            html += "<h2>Vulnerabilities Found</h2>"
            
            rows = self.result_table.rowCount()
            if rows == 0:
                html += "<p><i>No vulnerabilities detected.</i></p>"
                
            for i in range(rows):
                result = self.result_table.item(i, 0).data(Qt.ItemDataRole.UserRole)
                
                html += f"<h3>{i+1}. Parameter: {result.parameter}</h3>"
                html += "<ul>"
                html += f"<li><b>URL:</b> {result.url}</li>"
                html += f"<li><b>Reflection Type:</b> {result.reflection_type}</li>"
                html += f"<li><b>WAF Status:</b> {result.waf_status}</li>"
                html += f"<li><b>Payload Used:</b> <pre>{result.payload_used}</pre></li>"
                html += "</ul>"
                
                if result.ai_analysis:
                    html += "<h4>AI Diagnosis & Mitigation</h4>"
                    # Convert newlines to br for HTML
                    analysis_html = result.ai_analysis.replace("\n", "<br>")
                    html += f"<div style='background-color: #f0f0f0; padding: 10px;'>{analysis_html}</div>"
                else:
                    html += "<p><i>AI Analysis not generated for this item.</i></p>"
                
                html += "<hr>"
            
            document.setHtml(html)
            document.print(printer)
            
            QMessageBox.information(self, "Success", f"Report exported to {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export report: {str(e)}")
