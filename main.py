import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from datetime import datetime
from typing import Optional


class Orcamento:
    """Classes de calculos do orçamento."""
    
    # Valores base
    VALOR_APARTAMENTO_1Q = 700.00
    VALOR_CASA_1Q = 900.00
    VALOR_ESTUDIO = 1200.00
    
    # Valores adicionais
    ADICIONAL_APARTAMENTO_2Q = 200.00
    ADICIONAL_CASA_2Q = 250.00
    VAGA_GARAGEM_CASA_AP = 300.00
    VAGAS_ESTUDIO_BASE = 250.00  # 2 vagas
    VAGA_ESTUDIO_ADICIONAL = 60.00
    
    # Contrato
    VALOR_CONTRATO = 2000.00
    MAX_PARCELAS_CONTRATO = 5
    
    # Desconto
    DESCONTO_SEM_CRIANCAS = 0.05  # 5%

 #   construtor da classe

    def __init__(self):
        self.tipo_imovel: Optional[str] = None
        self.num_quartos: int = 1
        self.num_vagas: int = 0
        self.tem_criancas: bool = True
        self.num_parcelas_contrato: int = 1

#    calcular o valor base do aluguel

    def calcular_aluguel_base(self) -> float:
        """Calcula o valor base do aluguel conforme o tipo de imóvel."""
        if self.tipo_imovel == "Apartamento":
            valor = self.VALOR_APARTAMENTO_1Q
            if self.num_quartos == 2:
                valor += self.ADICIONAL_APARTAMENTO_2Q
            return valor
        elif self.tipo_imovel == "Casa":
            valor = self.VALOR_CASA_1Q
            if self.num_quartos == 2:
                valor += self.ADICIONAL_CASA_2Q
            return valor
        elif self.tipo_imovel == "Estúdio":
            return self.VALOR_ESTUDIO
        return 0.0
    
    def calcular_valor_vagas(self) -> float:
        """Calcula o valor adicional das vagas de garagem/estacionamento."""
        if self.tipo_imovel == "Estúdio":
            if self.num_vagas <= 2:
                return self.VAGAS_ESTUDIO_BASE if self.num_vagas > 0 else 0.0
            else:
                return self.VAGAS_ESTUDIO_BASE + (self.num_vagas - 2) * self.VAGA_ESTUDIO_ADICIONAL
        else:
            # Casas e Apartamentos
            return self.num_vagas * self.VAGA_GARAGEM_CASA_AP
    
    def calcular_desconto(self, valor_base: float) -> float:
        """Calcula o desconto aplicável."""
        if self.tipo_imovel == "Apartamento" and not self.tem_criancas:
            return valor_base * self.DESCONTO_SEM_CRIANCAS
        return 0.0
    
    def calcular_aluguel_mensal(self) -> float:
        """Calcula o valor final do aluguel mensal."""
        valor_base = self.calcular_aluguel_base()
        valor_vagas = self.calcular_valor_vagas()
        desconto = self.calcular_desconto(valor_base)
        
        return valor_base + valor_vagas - desconto
    
    def calcular_valor_parcela_contrato(self) -> float:
        """Calcula o valor de cada parcela do contrato."""
        if self.num_parcelas_contrato <= 0:
            self.num_parcelas_contrato = 1
        if self.num_parcelas_contrato > self.MAX_PARCELAS_CONTRATO:
            self.num_parcelas_contrato = self.MAX_PARCELAS_CONTRATO
        
        return self.VALOR_CONTRATO / self.num_parcelas_contrato
    
    def gerar_parcelas_mensais(self, num_parcelas: int = 12) -> list:
        """Gera uma lista com as parcelas mensais do aluguel."""
        aluguel_mensal = self.calcular_aluguel_mensal()
        parcelas = []
        
        for i in range(1, num_parcelas + 1):
            parcelas.append({
                'parcela': i,
                'valor': aluguel_mensal,
                'vencimento': self._calcular_vencimento(i)
            })
        
        return parcelas
    
    def _calcular_vencimento(self, parcela: int) -> str:
        """Calcula a data de vencimento da parcela."""
        hoje = datetime.now()
        mes = hoje.month + parcela - 1
        ano = hoje.year
        
        while mes > 12:
            mes -= 12
            ano += 1
        
        return f"{mes:02d}/{ano}"


class AplicacaoImobiliaria:
    """Classe principal da aplicação de imobiliária."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Sistema de Orçamento - Imobiliária R.M")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        self.orcamento = Orcamento()
        
        self._criar_interface()
        
    def _criar_interface(self):
        """Cria a interface gráfica da aplicação."""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Título
        titulo = ttk.Label(main_frame, text="Sistema de Orçamento Imobiliário", 
                          font=("Arial", 16, "bold"))
        titulo.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Tipo de Imóvel
        ttk.Label(main_frame, text="Tipo de Imóvel:", font=("Arial", 10)).grid(
            row=1, column=0, sticky=tk.W, pady=5)
        self.tipo_var = tk.StringVar(value="Apartamento")
        tipo_combo = ttk.Combobox(main_frame, textvariable=self.tipo_var,
                                 values=["Apartamento", "Casa", "Estúdio"],
                                 state="readonly", width=30)
        tipo_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        tipo_combo.bind("<<ComboboxSelected>>", self._on_tipo_change)
        
        # Número de Quartos
        ttk.Label(main_frame, text="Número de Quartos:", font=("Arial", 10)).grid(
            row=2, column=0, sticky=tk.W, pady=5)
        self.quartos_var = tk.IntVar(value=1)
        quartos_frame = ttk.Frame(main_frame)
        quartos_frame.grid(row=2, column=1, sticky=tk.W, pady=5)
        ttk.Radiobutton(quartos_frame, text="1 Quarto", variable=self.quartos_var,
                       value=1).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(quartos_frame, text="2 Quartos", variable=self.quartos_var,
                       value=2).pack(side=tk.LEFT, padx=5)
        
        # Número de Vagas
        ttk.Label(main_frame, text="Número de Vagas:", font=("Arial", 10)).grid(
            row=3, column=0, sticky=tk.W, pady=5)
        self.vagas_var = tk.IntVar(value=0)
        vagas_spin = ttk.Spinbox(main_frame, from_=0, to=10, 
                                textvariable=self.vagas_var, width=10)
        vagas_spin.grid(row=3, column=1, sticky=tk.W, pady=5)
        
        # Possui Crianças
        ttk.Label(main_frame, text="Possui Crianças:", font=("Arial", 10)).grid(
            row=4, column=0, sticky=tk.W, pady=5)
        self.criancas_var = tk.BooleanVar(value=True)
        criancas_frame = ttk.Frame(main_frame)
        criancas_frame.grid(row=4, column=1, sticky=tk.W, pady=5)
        ttk.Radiobutton(criancas_frame, text="Sim", variable=self.criancas_var,
                       value=True).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(criancas_frame, text="Não", variable=self.criancas_var,
                       value=False).pack(side=tk.LEFT, padx=5)
        
        # Parcelas do Contrato
        ttk.Label(main_frame, text="Parcelas do Contrato (até 5x):", 
                 font=("Arial", 10)).grid(row=5, column=0, sticky=tk.W, pady=5)
        self.parcelas_contrato_var = tk.IntVar(value=1)
        parcelas_spin = ttk.Spinbox(main_frame, from_=1, to=5,
                                   textvariable=self.parcelas_contrato_var, width=10)
        parcelas_spin.grid(row=5, column=1, sticky=tk.W, pady=5)
        
        # Separador
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).grid(
            row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=20)
        
        # Botões
        botoes_frame = ttk.Frame(main_frame)
        botoes_frame.grid(row=7, column=0, columnspan=2, pady=10)
        
        ttk.Button(botoes_frame, text="Gerar Orçamento", 
                  command=self._gerar_orcamento).pack(side=tk.LEFT, padx=5)
        ttk.Button(botoes_frame, text="Exportar CSV (12 parcelas)", 
                  command=self._exportar_csv).pack(side=tk.LEFT, padx=5)
        ttk.Button(botoes_frame, text="Limpar", 
                  command=self._limpar).pack(side=tk.LEFT, padx=5)
        
        # Área de Resultado
        ttk.Label(main_frame, text="Resultado do Orçamento:", 
                 font=("Arial", 12, "bold")).grid(
            row=8, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        
        # Frame para resultado com scrollbar
        resultado_frame = ttk.Frame(main_frame)
        resultado_frame.grid(row=9, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        resultado_frame.columnconfigure(0, weight=1)
        resultado_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(9, weight=1)
        
        scrollbar = ttk.Scrollbar(resultado_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.resultado_text = tk.Text(resultado_frame, height=15, width=70,
                                      yscrollcommand=scrollbar.set, wrap=tk.WORD,
                                      font=("Courier", 10))
        self.resultado_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.resultado_text.yview)
        
    def _on_tipo_change(self, event=None):
        """Atualiza a interface quando o tipo de imóvel muda."""
        tipo = self.tipo_var.get()
        if tipo == "Estúdio":
            # Estúdio não tem quartos
            self.quartos_var.set(1)
        elif tipo in ["Apartamento", "Casa"]:
            # Apartamento e Casa podem ter 1 ou 2 quartos
            pass
    
    def _gerar_orcamento(self):
        """Gera e exibe o orçamento completo."""
        try:
            # Atualizar objeto orçamento
            self.orcamento.tipo_imovel = self.tipo_var.get()
            self.orcamento.num_quartos = self.quartos_var.get()
            self.orcamento.num_vagas = self.vagas_var.get()
            self.orcamento.tem_criancas = self.criancas_var.get()
            self.orcamento.num_parcelas_contrato = self.parcelas_contrato_var.get()
            
            # Validar tipo de imóvel
            if not self.orcamento.tipo_imovel:
                messagebox.showerror("Erro", "Selecione o tipo de imóvel!")
                return
            
            # Calcular valores
            aluguel_base = self.orcamento.calcular_aluguel_base()
            valor_vagas = self.orcamento.calcular_valor_vagas()
            desconto = self.orcamento.calcular_desconto(aluguel_base)
            aluguel_mensal = self.orcamento.calcular_aluguel_mensal()
            valor_parcela_contrato = self.orcamento.calcular_valor_parcela_contrato()
            
            # Montar resultado
            resultado = "=" * 70 + "\n"
            resultado += "ORÇAMENTO IMOBILIÁRIO - R.M\n"
            resultado += "=" * 70 + "\n\n"
            
            resultado += f"Tipo de Imóvel: {self.orcamento.tipo_imovel}\n"
            resultado += f"Número de Quartos: {self.orcamento.num_quartos}\n"
            resultado += f"Número de Vagas: {self.orcamento.num_vagas}\n"
            resultado += f"Possui Crianças: {'Sim' if self.orcamento.tem_criancas else 'Não'}\n"
            resultado += "\n" + "-" * 70 + "\n\n"
            
            resultado += "DETALHAMENTO DO CÁLCULO:\n"
            resultado += f"Valor Base do Aluguel: R$ {aluguel_base:.2f}\n"
            
            if valor_vagas > 0:
                resultado += f"Valor das Vagas: R$ {valor_vagas:.2f}\n"
            
            if desconto > 0:
                resultado += f"Desconto (5% - sem crianças): R$ {desconto:.2f}\n"
            
            resultado += "\n" + "-" * 70 + "\n\n"
            resultado += f"ALUGUEL MENSAL: R$ {aluguel_mensal:.2f}\n\n"
            
            resultado += "CONTRATO IMOBILIÁRIO:\n"
            resultado += f"Valor Total do Contrato: R$ {self.orcamento.VALOR_CONTRATO:.2f}\n"
            resultado += f"Numero de Parcelas: {self.orcamento.num_parcelas_contrato}x\n"
            resultado += f"Valor de cada Parcela: R$ {valor_parcela_contrato:.2f}\n"
            
            resultado += "\n" + "=" * 70 + "\n"
            
            # Exibir resultado
            self.resultado_text.delete(1.0, tk.END)
            self.resultado_text.insert(1.0, resultado)
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar orçamento: {str(e)}")
    
    def _exportar_csv(self):
        """Exporta as 12 parcelas do orçamento para um arquivo CSV."""
        try:
            # Verificar se o orçamento foi gerado
            if not self.orcamento.tipo_imovel:
                messagebox.showwarning("Aviso", 
                    "Gere o orçamento primeiro antes de exportar!")
                return
            
            # Atualizar dados do orçamento
            self.orcamento.tipo_imovel = self.tipo_var.get()
            self.orcamento.num_quartos = self.quartos_var.get()
            self.orcamento.num_vagas = self.vagas_var.get()
            self.orcamento.tem_criancas = self.criancas_var.get()
            self.orcamento.num_parcelas_contrato = self.parcelas_contrato_var.get()
            
            # Gerar parcelas
            parcelas = self.orcamento.gerar_parcelas_mensais(12)
            
            # Solicitar local para salvar
            arquivo = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Salvar Orçamento CSV"
            )
            
            if arquivo:
                # Calcular valor da parcela do contrato
                valor_parcela_contrato = self.orcamento.calcular_valor_parcela_contrato()
                
                # Escrever CSV
                with open(arquivo, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f, delimiter=';')
                    
                    # Seção do Contrato
                    writer.writerow(['CONTRATO IMOBILIÁRIO'])
                    writer.writerow(['Valor Total do Contrato', f"R$ {self.orcamento.VALOR_CONTRATO:.2f}"])
                    writer.writerow(['Numero de Parcelas', f"{self.orcamento.num_parcelas_contrato}x"])
                    writer.writerow(['Valor de cada Parcela', f"R$ {valor_parcela_contrato:.2f}"])
                    writer.writerow([])  
                    
                    # Seção das Parcelas Mensais do Aluguel
                    writer.writerow(['PARCELAS MENSais DO ALUGUEL'])
                    writer.writerow(['Parcela', 'Valor (R$)', 'Vencimento'])
                    
                    for parcela in parcelas:
                        writer.writerow([
                            parcela['parcela'],
                            f"{parcela['valor']:.2f}",
                            parcela['vencimento']
                        ])
                
                messagebox.showinfo("Sucesso", 
                    f"Arquivo CSV exportado com sucesso!\n{arquivo}")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar CSV: {str(e)}")
    
    def _limpar(self):
        """Limpa todos os campos e resultados."""
        self.tipo_var.set("Apartamento")
        self.quartos_var.set(1)
        self.vagas_var.set(0)
        self.criancas_var.set(True)
        self.parcelas_contrato_var.set(1)
        self.resultado_text.delete(1.0, tk.END)
        self.orcamento = Orcamento()


def main():
    """Função principal para iniciar a aplicação."""
    root = tk.Tk()
    app = AplicacaoImobiliaria(root)
    root.mainloop()


if __name__ == "__main__":
    main()

