"""
Página 4 — Red de co-ocurrencias de investigadores

Grafo de co-ocurrencias de investigadores en proyectos Fondecyt 2012-2019.
"""

import pickle

import dash
import dash_bootstrap_components as dbc
import networkx as nx
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html, no_update
from dashvis import DashNetwork

from data_process import build_researcher_meta, nx_graph_to_vis_data
from network_options import options

dash.register_page(
    __name__,
    path="/page4",
    name="Red de co-ocurrencias de investigadores",
    title="Red de investigadores de proyectos Fondecyt",
    description="Grafo de co-ocurrencias de investigadores en proyectos Fondecyt 2012-2019",
)

with open("./data/g_researches_nx_v5.pkl", "rb") as in_file:
    nx_graph = pickle.load(in_file)

df_proyectos = pd.read_csv("./data/proyectos_fondecyt_2012-2019.csv")
meta = build_researcher_meta(df_proyectos, names=nx_graph.nodes())
graph_data, id_to_label = nx_graph_to_vis_data(nx_graph=nx_graph, meta=meta)
df_centralities_measures = pd.read_csv("./data/centralities_measures.csv")
df_centralities_measures.set_index("nombre_completo", inplace=True)

researchers_network = DashNetwork(
    id="network-2",
    style={"height": graph_data["height"], "width": graph_data["width"]},
    options=options.default_options_,
    data={
        "nodes": graph_data["nodes"],
        "edges": graph_data["edges"],
    },
    enableHciEvents=["selectNode"],
    enablePhysicsEvents=False,
    enableOtherEvents=False,
)

n_components = nx.number_connected_components(nx_graph)
n_nodes = nx_graph.number_of_nodes()
n_edges = nx_graph.number_of_edges()
avg_clustering = nx.average_clustering(nx_graph)
degree_assortativity = nx.degree_assortativity_coefficient(nx_graph)
density = nx.density(nx_graph)

info_text = (
    f"num. subgrafos: {n_components}; num. nodos: {n_nodes}; num. aristas: {n_edges}; "
    f"densidad: {density:.4f}; clustering promedio: {avg_clustering:.3f}; "
    f"degree assortativity: {degree_assortativity:.3f}"
)

# promedios de centralidad del dataset (antes hardcodeados en el callback)
centrality_means = df_centralities_measures[["DGC", "BTC", "EVC", "PRC"]].mean().tolist()

# grado máximo real: bins dinámicos del histograma (antes fijos 0-30)
max_degree = int(df_centralities_measures["degree"].max())

modal = dbc.Modal(
    [
        dbc.ModalHeader(html.P("Cargando visualización...", className="fw-bold mb-0")),
        dbc.ModalBody(
            [
                html.P("El proceso de carga del grafo puede tardar unos segundos."),
                html.P("Puedes cerrar este cuadro."),
            ]
        ),
        dbc.ModalFooter(
            dbc.Button("Cerrar", id="modal-close", className="ml-auto", n_clicks=0)
        ),
    ],
    id="modal-1",
    is_open=True,
)

layout = html.Div(
    [
        modal,
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.H2(
                            "Explorando la Red Científica: Colaboraciones en Proyectos Fondecyt"
                        )
                    ],
                    width={"size": 7},
                    align="start",
                ),
                dbc.Col(
                    [
                        html.P(
                            """
                        Haz zoom para ver los nombres de los investigadores. Dejando el puntero sobre un nodo se desplegarán las universidades patrocinantes.
                        Dejando el puntero sobre una arista se verán los folios de los proyectos en los cuales participaron los nodos unidos. 
                        """,
                            className="text-secondary fs-6 p-0 lh-sm text-end",
                        )
                    ],
                    width={"size": 5},
                    align="end",
                ),
            ],
            class_name="mt-4 mb-4",
        ),
        dbc.Row(
            [
                dbc.Col(
                    [
                        dbc.Card(
                            [
                                dbc.CardBody(
                                    [
                                        html.H4(
                                            "Co-ocurrencias de investigadores",
                                            className="card-title",
                                        ),
                                        html.H5(
                                            "Redes de colaboración entre académicos",
                                            className="card-subtitle text-secondary",
                                        ),
                                        html.Br(),
                                        html.P(
                                            "Se establece una arista entre dos investigadores si han trabajado en el mismo proyecto. El grosor de la arista refleja el número de colaboraciones.",
                                            className="card-text text-info",
                                        ),
                                        html.P(
                                            "El tamaño de cada nodo refleja el número de sus conexiones: Mientras más conexiones, mayor es el área de cada nodo.",
                                            className="card-text text-info",
                                        ),
                                        html.P(
                                            "Se consideran todos los años del data set en conjunto. No se dibujan los investigadores sin colaboraciones.",
                                            className="card-text text-info",
                                        ),
                                    ]
                                )
                            ]
                        )
                    ],
                    width={"size": 2},
                ),
                dbc.Col(
                    [dbc.Spinner(html.Div([researchers_network]), color="info")],
                    width={"size": 10},
                    className="border-2 border-top border-bottom border-primary",
                ),
            ]
        ),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.P(
                            info_text,
                            id="info-graph-1",
                            className="text-secondary fs-6 p-0 lh-sm text-end",
                        ),
                    ],
                    width={"size": 11, "offset": 1},
                )
            ],
            class_name="mt-1 mb-3",
        ),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.H5(
                            id="title-plot-1",
                            className="invisible text-primary text-center",
                        ),
                        dcc.Graph(
                            id="nodes-comparison-1",
                            className="invisible",
                            config={"displayModeBar": False},
                        ),
                    ],
                    width={"size": 6},
                    class_name="ml-1 mr-3",
                ),
                dbc.Col(
                    [
                        html.H5(
                            id="title-plot-2",
                            children=["Número de colaboraciones en contexto"],
                            className="invisible text-primary text-center",
                        ),
                        dcc.Graph(
                            id="degree-histogram-1",
                            className="invisible",
                            config={"displayModeBar": False},
                        ),
                    ],
                    width={"size": 6},
                    class_name="ml-3 mr-1",
                ),
            ],
            class_name="mt-2",
            justify="evenly",
        ),
    ]
)


@callback(
    Output("modal-1", "is_open"),
    [Input("modal-close", "n_clicks")],
    prevent_initial_call=True,
)
def close_modal(n_clicks):
    if n_clicks > 0:
        return False
    return True


@callback(
    Output("nodes-comparison-1", "figure"),
    Output("nodes-comparison-1", "className"),
    Output("title-plot-1", "className"),
    Output("title-plot-1", "children"),
    Output("title-plot-2", "className"),
    Input("network-2", "selectNode"),
    prevent_initial_call=True,
)
def node_comparison(selected_node_dict):
    if not selected_node_dict:
        return no_update, "invisible", "invisible", "", "invisible"
    node_selected_id = selected_node_dict["nodes"][0]
    node_label = id_to_label[node_selected_id]
    # columnas explícitas (antes slice posicional [-2]: descartaba degree y clustering)
    node_statistics = df_centralities_measures.loc[node_label, ["DGC", "BTC", "EVC", "PRC"]]

    centralities_labels = {
        "DGC": "Degree centrality",
        "BTC": "Betweenness centrality",
        "EVC": "Eigenvector centrality",
        "PRC": "Page rank",
    }

    fig = go.Figure()
    points_graph = go.Scatter(
        x=node_statistics.values,
        y=[
            centralities_labels[abr].replace(" ", "<br>")
            for abr in node_statistics.index
        ],
        name="Investigador",
        marker=dict(
            color="#3394D5",
            line_color="#3394D5",
            symbol="diamond",
            line_width=1.0,
            size=17,
        ),
        mode="markers",
    )

    points_descriptive = go.Scatter(
        x=centrality_means,
        y=[
            centralities_labels[abr].replace(" ", "<br>")
            for abr in node_statistics.index
        ],
        name="Promedio",
        marker=dict(
            color="#91A1A2",
            line_color="rgba(156, 165, 196, 1.0)",
            symbol="line-ns",
            line_width=2.5,
            size=19,
        ),
        mode="markers",
    )

    fig.add_trace(points_graph)
    fig.add_trace(points_descriptive)
    fig.update_layout(
        xaxis=dict(
            showgrid=True,
            showline=True,
            linecolor="rgb(102, 102, 102)",
            tickfont_color="rgb(102, 102, 102)",
            showticklabels=True,
            ticks="outside",
            tickcolor="rgb(102, 102, 102)",
            ticktext=[
                centralities_labels[abr].replace(" ", "<br>")
                for abr in node_statistics.index
            ],
        ),
        yaxis=dict(showgrid=True, showline=False, tickfont=dict(size=14)),
        margin=dict(l=40, r=40, b=50, t=40),
        legend=dict(
            orientation="h",
            font_size=12,
            yanchor="bottom",
            y=-0.2,
            xanchor="right",
            x=0.6,
        ),
        width=800,
        paper_bgcolor="white",
        plot_bgcolor="white",
        hovermode="closest",
    )

    title = f"Métricas de Centralidad de {node_label.title()}"

    return fig, "visible", "visible", title, "visible"


@callback(
    Output("degree-histogram-1", "figure"),
    Output("degree-histogram-1", "className"),
    Input("network-2", "selectNode"),
    prevent_initial_call=True,
)
def degree_histogram(selected_node_dict):
    if not selected_node_dict:
        return no_update, "invisible"

    node_selected_id = selected_node_dict["nodes"][0]
    node_label = id_to_label[node_selected_id]
    node_statistics = df_centralities_measures.loc[node_label].copy()
    node_degree = int(node_statistics["degree"])

    # bins dinámicos con count exacto de colores = bins (antes fijos 0-30 / 31 colores)
    colors = [
        "#3394D5" if degree == node_degree else "#E6E9EA"
        for degree in range(max_degree + 1)
    ]

    fig = go.Figure()
    hist_1 = go.Histogram(
        x=df_centralities_measures["degree"].values,
        xbins=dict(start=0, end=max_degree + 1, size=1),
        marker=dict(color=colors),
        histfunc="count",
    )
    fig.add_trace(hist_1)
    fig.update_layout(
        xaxis_title_text="Degree",  # xaxis label
        yaxis_title_text="Count",  # yaxis label
        bargap=0.05,  # gap between bars of adjacent location coordinates
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=False),
        paper_bgcolor="white",
        plot_bgcolor="white",
    )

    return fig, "visible"
