import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import analysis


class StatistiqueApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Analyse Statistique et Régression Linéaire")
        self.root.geometry("900x600")
        
        self.data = None
        self.selected_y = None
        self.selected_x = []
        
        self.create_widgets()
    
    def create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Bouton charger fichier
        btn_load = ttk.Button(
            main_frame, text="Charger un fichier Excel", command=self.load_file
        )
        btn_load.grid(row=0, column=0, columnspan=2, pady=10, sticky=tk.W)
        
        # Label nom du fichier
        self.file_label = ttk.Label(main_frame, text="Aucun fichier chargé")
        self.file_label.grid(row=1, column=0, columnspan=2, pady=5, sticky=tk.W)
        
        # Frame pour la sélection des colonnes
        self.selection_frame = ttk.LabelFrame(
            main_frame, text="Sélection des variables", padding="10"
        )
        self.selection_frame.grid(
            row=2, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E)
        )
        
        # Variable Y
        ttk.Label(self.selection_frame, text="Variable Y (dépendante):").grid(
            row=0, column=0, sticky=tk.W, pady=5
        )
        self.y_combo = ttk.Combobox(self.selection_frame, state="readonly", width=30)
        self.y_combo.grid(row=0, column=1, pady=5, padx=5)
        
        # Variables X
        ttk.Label(self.selection_frame, text="Variables X (indépendantes):").grid(
            row=1, column=0, sticky=tk.W, pady=5
        )
        
        self.x_listbox = tk.Listbox(
            self.selection_frame, selectmode=tk.MULTIPLE, height=6, width=35
        )
        self.x_listbox.grid(row=1, column=1, pady=5, padx=5)
        
        scrollbar = ttk.Scrollbar(
            self.selection_frame, orient=tk.VERTICAL, command=self.x_listbox.yview
        )
        scrollbar.grid(row=1, column=2, sticky=(tk.N, tk.S))
        self.x_listbox.config(yscrollcommand=scrollbar.set)
        
        # Bouton analyser
        btn_analyze = ttk.Button(
            main_frame, text="Analyser", command=self.analyze_data
        )
        btn_analyze.grid(row=3, column=0, columnspan=2, pady=20)
        
        # Aperçu des données
        data_frame = ttk.LabelFrame(
            main_frame, text="Aperçu des données", padding="10"
        )
        data_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.tree = ttk.Treeview(data_frame, height=10)
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        tree_scroll = ttk.Scrollbar(
            data_frame, orient=tk.VERTICAL, command=self.tree.yview
        )
        tree_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree.config(yscrollcommand=tree_scroll.set)
        
        # Configuration du redimensionnement
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        data_frame.columnconfigure(0, weight=1)
        data_frame.rowconfigure(0, weight=1)
    
    def load_file(self):
        file_path = filedialog.askopenfilename(
            title="Sélectionner un fichier Excel",
            filetypes=[("Excel files", "*.xlsx *.xls")],
        )
        
        if file_path:
            try:
                self.data = pd.read_excel(file_path)
                self.file_label.config(text=f"Fichier: {file_path.split('/')[-1]}")
                self.update_column_selection()
                self.display_data_preview()
                messagebox.showinfo("Succès", "Fichier chargé avec succès!")
            except Exception as e:
                messagebox.showerror("Erreur", f"Impossible de charger: {str(e)}")
    
    def update_column_selection(self):
        numeric_cols = self.data.select_dtypes(include=["number"]).columns.tolist()
        
        self.y_combo["values"] = numeric_cols
        
        self.x_listbox.delete(0, tk.END)
        for col in numeric_cols:
            self.x_listbox.insert(tk.END, col)
    
    def display_data_preview(self):
        self.tree.delete(*self.tree.get_children())
        
        self.tree["columns"] = list(self.data.columns)
        self.tree["show"] = "headings"
        
        for col in self.data.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        for idx, row in self.data.head(20).iterrows():
            self.tree.insert("", tk.END, values=list(row))
    
    def analyze_data(self):
        if self.data is None:
            messagebox.showwarning("Attention", "Veuillez charger un fichier d'abord")
            return
        
        y_col = self.y_combo.get()
        x_indices = self.x_listbox.curselection()
        
        if not y_col:
            messagebox.showwarning("Attention", "Veuillez sélectionner la variable Y")
            return
        
        if not x_indices:
            messagebox.showwarning(
                "Attention", "Veuillez sélectionner au moins une variable X"
            )
            return
        
        x_cols = [self.x_listbox.get(i) for i in x_indices]
        
        if y_col in x_cols:
            messagebox.showwarning(
                "Attention", "La variable Y ne peut pas être dans les variables X"
            )
            return
        
        # Calculer les statistiques
        stats_result = analysis.calculate_statistics(self.data)
        
        # Régression
        y = self.data[y_col]
        
        if len(x_cols) == 1:
            # Régression simple
            X = self.data[x_cols[0]]
            regression_result = analysis.simple_linear_regression(X, y)
            self.show_results(stats_result, regression_result, "simple")
            self.plot_simple_regression(
                regression_result, x_cols[0], y_col
            )
        else:
            # Régression multiple
            X = self.data[x_cols]
            regression_result = analysis.multiple_linear_regression(X, y)
            self.show_results(stats_result, regression_result, "multiple")
            self.plot_multiple_regression(regression_result, x_cols, y_col)
    
    def show_results(self, stats, regression, reg_type):
        result_window = tk.Toplevel(self.root)
        result_window.title("Résultats de l'analyse")
        result_window.geometry("600x500")
        
        text_widget = tk.Text(result_window, wrap=tk.WORD, padx=10, pady=10)
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(
            result_window, orient=tk.VERTICAL, command=text_widget.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)
        
        # Statistiques descriptives
        text_widget.insert(tk.END, "=== STATISTIQUES DESCRIPTIVES ===\n\n")
        for col, values in stats.items():
            text_widget.insert(tk.END, f"{col}:\n")
            for stat, value in values.items():
                text_widget.insert(tk.END, f"  {stat}: {value:.4f}\n")
            text_widget.insert(tk.END, "\n")
        
        # Régression
        text_widget.insert(tk.END, "\n=== RÉGRESSION LINÉAIRE ===\n\n")
        text_widget.insert(tk.END, f"Type: {reg_type.upper()}\n")
        text_widget.insert(tk.END, f"Équation: {regression['équation']}\n")
        text_widget.insert(tk.END, f"R² (coefficient de détermination): {regression['r2']:.4f}\n")
        
        if reg_type == "multiple":
            text_widget.insert(tk.END, "\nCoefficients individuels:\n")
            for var, coef in regression["coefficients"].items():
                text_widget.insert(tk.END, f"  {var}: {coef:.4f}\n")
        
        text_widget.config(state=tk.DISABLED)
    
    def plot_simple_regression(self, regression, x_label, y_label):
        fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.scatter(
            regression["X_clean"], regression["y_clean"],
            alpha=0.6, label="Données observées"
        )
        ax.plot(
            regression["X_clean"], regression["y_pred"],
            color="red", linewidth=2, label="Droite de régression"
        )
        
        ax.set_xlabel(x_label)
        ax.set_ylabel(y_label)
        ax.set_title(f"Régression Linéaire Simple\n{regression['équation']}")
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()
    
    def plot_multiple_regression(self, regression, x_labels, y_label):
        n_vars = len(x_labels)
        
        fig, axes = plt.subplots(1, n_vars, figsize=(6 * n_vars, 5))
        if n_vars == 1:
            axes = [axes]
        
        for i, x_label in enumerate(x_labels):
            axes[i].scatter(
                regression["X_clean"][:, i], regression["y_clean"],
                alpha=0.6, label="Données observées"
            )
            axes[i].set_xlabel(x_label)
            axes[i].set_ylabel(y_label)
            axes[i].set_title(f"{y_label} vs {x_label}")
            axes[i].grid(True, alpha=0.3)
        
        fig.suptitle(
            f"Régression Linéaire Multiple\n{regression['équation']}\nR² = {regression['r2']:.4f}",
            fontsize=12
        )
        
        plt.tight_layout()
        plt.show()


def main():
    root = tk.Tk()
    app = StatistiqueApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()