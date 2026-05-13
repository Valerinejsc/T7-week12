from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QHeaderView,
)

from chart_widget import NetflixChartWidget
from data_loader import (
    filter_by_country,
    filter_by_type,
    get_countries,
    get_most_common_rating,
    get_total_content,
    get_total_movies,
    get_total_tvshows,
    get_types,
    load_netflix_data,
    search_by_title,
    summarize_country,
    summarize_release_year,
    summarize_type,
)

class DashboardWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Netflix Analytics Dashboard")

        self.resize(1000, 800) 

        csv_path = Path(__file__).parent / "data" / "netflix_titles.csv"
        self.df = load_netflix_data(csv_path)

        self.setup_ui()
        self.load_stylesheet()
        self.update_dashboard()

    def load_stylesheet(self):
        """Membaca file style.qss dan menerapkannya ke aplikasi"""
        try:
            qss_path = Path(__file__).parent / "style.qss"
            if qss_path.exists():
                with open(qss_path, "r") as f:
                    self.setStyleSheet(f.read())
            else:
                print("Peringatan: file style.qss tidak ditemukan.")
        except Exception as e:
            print(f"Gagal memuat stylesheet: {e}")

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        self.title_label = QLabel("NETFLIX ANALYTICS DASHBOARD")
        self.title_label.setObjectName("TitleLabel")
        self.title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.title_label)

        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel("Type:"))
        self.type_filter = QComboBox()
        self.type_filter.addItems(get_types(self.df))
        self.type_filter.currentTextChanged.connect(self.update_dashboard)
        filter_layout.addWidget(self.type_filter)

        filter_layout.addWidget(QLabel("Country:"))
        self.country_filter = QComboBox()
        self.country_filter.addItems(get_countries(self.df))
        self.country_filter.currentTextChanged.connect(self.update_dashboard)
        filter_layout.addWidget(self.country_filter)

        filter_layout.addWidget(QLabel("Chart:"))
        self.chart_type = QComboBox()
        self.chart_type.addItems(["Bar Chart", "Line Chart", "Pie Chart"])
        self.chart_type.currentTextChanged.connect(self.update_dashboard)
        filter_layout.addWidget(self.chart_type)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search title...")
        self.search_input.textChanged.connect(self.update_dashboard)
        filter_layout.addWidget(self.search_input)

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.refresh_data)
        filter_layout.addWidget(self.refresh_button)

        self.export_button = QPushButton("Export PNG")
        self.export_button.setObjectName("ExportButton") 
        self.export_button.clicked.connect(self.export_chart)
        filter_layout.addWidget(self.export_button)

        main_layout.addLayout(filter_layout)

        self.summary_label = QLabel()
        self.summary_label.setObjectName("SummaryLabel") 
        main_layout.addWidget(self.summary_label)

        content_layout = QVBoxLayout() 

        self.table = QTableWidget()
        self.table.setSortingEnabled(True)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False) 
        
        content_layout.addWidget(QLabel("Data Table Preview:"), stretch=0)
        content_layout.addWidget(self.table, stretch=1) 

        self.chart = NetflixChartWidget()
        content_layout.addWidget(QLabel("Visualization:"), stretch=0)
        content_layout.addWidget(self.chart, stretch=2)

        main_layout.addLayout(content_layout)

    def update_dashboard(self):
        selected_type = self.type_filter.currentText()
        selected_country = self.country_filter.currentText()
        chart_type = self.chart_type.currentText()
        keyword = self.search_input.text()

        filtered_df = filter_by_type(self.df, selected_type)
        filtered_df = filter_by_country(filtered_df, selected_country)
        filtered_df = search_by_title(filtered_df, keyword)

        if chart_type == "Pie Chart":
            summary = summarize_type(filtered_df)
            chart_title = "Movie vs TV Show Distribution"
        elif chart_type == "Line Chart":
            summary = summarize_release_year(filtered_df)
            chart_title = "Content Released per Year"
        else:
            summary = summarize_country(filtered_df)
            chart_title = "Top Contributing Countries"

        self.update_summary(filtered_df)
        self.update_table(filtered_df)
        self.chart.plot(summary, chart_type, chart_title)

    def update_summary(self, df):
        self.summary_label.setText(
            f"Total Content: {get_total_content(df)} | "
            f"Movies: {get_total_movies(df)} | "
            f"TV Shows: {get_total_tvshows(df)} | "
            f"Most Common Rating: {get_most_common_rating(df)}"
        )

    def update_table(self, df):
        columns = ["title", "type", "country", "release_year", "rating", "duration"]
        headers = ["Title", "Type", "Country", "Year", "Rating", "Duration"]

        display_df = df.head(100).reset_index(drop=True)
        
        self.table.setRowCount(len(display_df))
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(headers)

        for row_index, row in display_df.iterrows():
            for col_index, column in enumerate(columns):
                item = QTableWidgetItem(str(row[column]))
                self.table.setItem(row_index, col_index, item)

    def refresh_data(self):
        csv_path = Path(__file__).parent / "data" / "netflix_titles.csv"
        self.df = load_netflix_data(csv_path)
        self.update_dashboard()

    def export_chart(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Chart", "netflix_analytics.png", "PNG Files (*.png)"
        )
        if file_path:
            self.chart.save_chart(file_path)