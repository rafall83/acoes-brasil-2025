from flask import Flask, render_template
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.offline as pyo

app = Flask(__name__)

ACOES = {
    "Petrobras": "PETR4.SA",
    "Itaú": "ITUB4.SA",
    "Vale": "VALE3.SA",
}

CORES = {
    "Petrobras": "#00B4D8",
    "Itaú": "#F4A261",
    "Vale": "#2DC653",
}


def buscar_dados():
    dados = {}
    for nome, ticker in ACOES.items():
        df = yf.download(ticker, start="2025-01-01", auto_adjust=True, progress=False)
        if not df.empty:
            dados[nome] = df["Close"].squeeze()
    return dados


def calcular_resumo(dados):
    resumo = []
    for nome, serie in dados.items():
        preco_atual = float(serie.iloc[-1])
        preco_inicio = float(serie.iloc[0])
        variacao = ((preco_atual - preco_inicio) / preco_inicio) * 100
        maximo = float(serie.max())
        minimo = float(serie.min())
        resumo.append({
            "nome": nome,
            "ticker": ACOES[nome],
            "preco": f"R$ {preco_atual:.2f}",
            "variacao": f"{variacao:+.2f}%",
            "variacao_positiva": variacao >= 0,
            "maximo": f"R$ {maximo:.2f}",
            "minimo": f"R$ {minimo:.2f}",
        })
    return resumo


def gerar_grafico_preco(dados):
    fig = go.Figure()
    for nome, serie in dados.items():
        fig.add_trace(go.Scatter(
            x=serie.index,
            y=serie.values,
            name=nome,
            line=dict(color=CORES[nome], width=2),
            hovertemplate=f"<b>{nome}</b><br>Data: %{{x|%d/%m/%Y}}<br>Preço: R$ %{{y:.2f}}<extra></extra>",
        ))
    fig.update_layout(
        title="Cotação Histórica — 2025",
        xaxis_title="Data",
        yaxis_title="Preço (R$)",
        plot_bgcolor="#1a1a2e",
        paper_bgcolor="#16213e",
        font=dict(color="#e0e0e0"),
        legend=dict(bgcolor="#0f3460", bordercolor="#444", borderwidth=1),
        hovermode="x unified",
        xaxis=dict(gridcolor="#2a2a4a"),
        yaxis=dict(gridcolor="#2a2a4a"),
    )
    return pyo.plot(fig, output_type="div", include_plotlyjs=False)


def gerar_grafico_performance(dados):
    fig = go.Figure()
    for nome, serie in dados.items():
        perf = ((serie / serie.iloc[0]) - 1) * 100
        fig.add_trace(go.Scatter(
            x=perf.index,
            y=perf.values,
            name=nome,
            line=dict(color=CORES[nome], width=2),
            hovertemplate=f"<b>{nome}</b><br>Data: %{{x|%d/%m/%Y}}<br>Variação: %{{y:+.2f}}%<extra></extra>",
        ))
    fig.add_hline(y=0, line_dash="dash", line_color="#888", opacity=0.5)
    fig.update_layout(
        title="Performance Acumulada — 2025 (%)",
        xaxis_title="Data",
        yaxis_title="Variação (%)",
        plot_bgcolor="#1a1a2e",
        paper_bgcolor="#16213e",
        font=dict(color="#e0e0e0"),
        legend=dict(bgcolor="#0f3460", bordercolor="#444", borderwidth=1),
        hovermode="x unified",
        xaxis=dict(gridcolor="#2a2a4a"),
        yaxis=dict(gridcolor="#2a2a4a", ticksuffix="%"),
    )
    return pyo.plot(fig, output_type="div", include_plotlyjs=False)


@app.route("/")
def index():
    dados = buscar_dados()
    resumo = calcular_resumo(dados)
    grafico_preco = gerar_grafico_preco(dados)
    grafico_performance = gerar_grafico_performance(dados)
    return render_template(
        "index.html",
        resumo=resumo,
        grafico_preco=grafico_preco,
        grafico_performance=grafico_performance,
    )


if __name__ == "__main__":
    app.run(debug=False)
