from PySide6.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class NetflixChartWidget(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.figure = Figure(figsize=(6, 4), tight_layout=True, facecolor='#141414')
        self.canvas = FigureCanvas(self.figure)

        layout.addWidget(self.canvas)

    def plot(self, summary, chart_type, title):
        self.figure.clear()
        
        self.figure.patch.set_facecolor('#141414')

        ax = self.figure.add_subplot(111)
        ax.set_facecolor('#1f1f1f')

        labels = summary.iloc[:, 0].astype(str).tolist()
        counts = summary.iloc[:, 1].tolist()

        primary_color = "#E50914"
        text_color = "#FFFFFF"
        grid_color = "#444444"

        if chart_type == "Bar Chart":
            ax.bar(labels, counts, color=primary_color, edgecolor="white", linewidth=0.5)
            ax.set_xlabel("Kategori", color=text_color)
            ax.set_ylabel("Jumlah Content", color=text_color)

            ax.tick_params(axis="x", rotation=30, labelsize=9)

        elif chart_type == "Line Chart":
            ax.plot(
                labels,
                counts,
                marker="o",
                markersize=6,
                linewidth=2,
                color="#00C897",
                markerfacecolor=primary_color
            )
            ax.set_xlabel("Tahun", color=text_color)
            ax.set_ylabel("Jumlah Content", color=text_color)
            ax.xaxis.set_major_locator(ax.get_yaxis().get_major_locator()) 

        elif chart_type == "Pie Chart":
            wedges, texts, autotexts = ax.pie(
                counts,
                labels=labels,
                autopct="%1.1f%%",
                startangle=90,
                colors=[primary_color, "#333333", "#564d4d", "#b20710"]
            )
            for text in texts:
                text.set_color(text_color)
            for autotext in autotexts:
                autotext.set_color("white")
                autotext.set_weight('bold')

            ax.axis("equal")

        ax.set_title(title, color=text_color, fontweight='bold', fontsize=14)
        ax.tick_params(colors=text_color) 

        for spine in ax.spines.values():
            spine.set_edgecolor(grid_color)

        ax.grid(True, axis='y', color=grid_color, linestyle='--', alpha=0.3)

        self.canvas.draw()

    def save_chart(self, path):
        self.figure.savefig(path, facecolor=self.figure.get_facecolor())