import hashlib
import json
import os

import networkx as nx
import numpy as np
import pandas as pd
from pyvis.network import Network


LAYOUT_CACHE = "./data/page4_layout_v5.json"


def _graph_fingerprint(G: nx.Graph) -> str:
    """Huella del grafo (nodos + aristas): lo que determina el layout."""
    nodes = "|".join(sorted(str(n) for n in G.nodes()))
    edges = "|".join(sorted(f"{u}-{v}" for u, v in G.edges()))
    return hashlib.sha256((nodes + "#" + edges).encode()).hexdigest()[:16]


def _compute_positions(G: nx.Graph, seed: int, target_edge: float) -> dict:
    """spring_layout global re-escalado a longitud de arista mediana ~ target_edge.

    nx.spring_layout normaliza el resultado a una caja unitaria, por lo que hay
    que re-escalar para que las aristas queden del orden de target_edge (y los
    nodos de radio 7-34 px no queden diminutos en relación con las aristas).
    """
    pos = nx.spring_layout(G, seed=seed, iterations=50)
    lens = [np.linalg.norm(np.array(pos[u]) - np.array(pos[v])) for u, v in G.edges()]
    scale = target_edge / float(np.median(lens))
    xs = np.array([pos[n][0] for n in G.nodes()])
    ys = np.array([pos[n][1] for n in G.nodes()])
    cx, cy = xs.mean(), ys.mean()
    return {
        n: (round((pos[n][0] - cx) * scale, 1), round((pos[n][1] - cy) * scale, 1))
        for n in G.nodes()
    }


def nx_graph_to_vis_data(nx_graph: nx.Graph = None, seed: int = 42,
                         target_edge: float = 120.0):
    """Datos nodes/edges para DashNetwork con posiciones precomputadas (caché a disco).

    Construye los dicts directamente desde NetworkX (sin pyvis/jsonpickle/
    literal_eval). Reemplaza a nx_to_pyvis_process. Devuelve (graph_data,
    id_to_label), donde graph_data incluye además height/width para el style.
    """
    fp = _graph_fingerprint(nx_graph)
    pos = None
    if os.path.exists(LAYOUT_CACHE):
        try:
            with open(LAYOUT_CACHE) as f:
                c = json.load(f)
            if (c.get("fingerprint") == fp and c.get("seed") == seed
                    and c.get("target_edge") == target_edge
                    and set(c["positions"]) == {str(n) for n in nx_graph.nodes()}):
                pos = {n: tuple(v) for n, v in c["positions"].items()}
        except Exception:
            pos = None  # caché corrupta -> recalcular
    if pos is None:
        pos = _compute_positions(nx_graph, seed, target_edge)
        with open(LAYOUT_CACHE, "w") as f:
            json.dump(
                {"fingerprint": fp, "seed": seed, "target_edge": target_edge,
                 "positions": {str(n): list(p) for n, p in pos.items()}}, f)

    node_ids = {name: i for i, name in enumerate(nx_graph.nodes(), start=1)}
    id_to_label = {i: name for name, i in node_ids.items()}
    degrees = dict(nx_graph.degree())

    nodes = [
        {"id": node_ids[name], "label": d["label"], "title": d["title"],
         "size": 6 + degrees[name],  # radio 7-34 px
         "x": pos[name][0], "y": pos[name][1]}
        for name, d in nx_graph.nodes(data=True)
    ]

    edges = []
    for u, v, d in nx_graph.edges(data=True):
        e = {"from": node_ids[u], "to": node_ids[v]}
        # el default de vis-network es width=1: no serializar las aristas de peso 1
        if d["weight"] > 1:
            e["width"] = 1 + 0.75 * (d["weight"] - 1)  # 1.75-4.75 px
        if "title" in d:  # 99 aristas no tienen folio
            e["title"] = d["title"]
        edges.append(e)

    graph_data = {"nodes": nodes, "edges": edges, "height": "800px", "width": "100%"}
    return graph_data, id_to_label



def filter_kgraph_nx_to_pyvis(df:pd.DataFrame,
                    year:int=None,
                    university:str=None,
                    k_layout:float=None) -> Network:
    df = df.copy()
    G = nx.MultiDiGraph()
    if not year or not university:
        raise TypeError("Both, year and university name, are required.")

    if (year and university):
        query = f"año_concurso == {year} & institucion_patrocinante == '{university}'"
        df = df.query(query)
    
    for folio, group in df.groupby('folioproy'):
        project_type = group['instrumento'].unique()[0]
        researches = group['nombre_completo'].unique().tolist()
        grades = group['calidad'].unique()
        inst = group['institucion_patrocinante'].unique().tolist()
        year = group['año_concurso'].unique()[0]
        area = group['area_estudio'].unique()[0]
        calification = group['nota_proyecto'].unique()[0]
        
        # Agregado de nodos y aristas
        G.add_node(
            folio,
            label=f'{folio}',
            group='Proyectos',
            title=f'Nota: {str(calification)}\nTipo: {str(project_type)}'
        )
        G.add_node(str(year), label=f'{year}', group='Año', title=f'Año proyectos {str(year)}')
        G.add_node(area, label=f'{area}', group='Areas de estudio')
        for u in inst:
            G.add_node(u, label=f'{u}', group='Instituciones')
            G.add_edge(folio, u, label='patrocinado_por')
       
        G.add_edge(folio, str(year), label='año_adjudicacion')
        G.add_edge(folio, area, label='area_estudio', title=f'Área de estudio: {area}')
        
        for researcher, grade in zip(researches, grades):
            G.add_node(researcher, label=f'{researcher}', title=grade.title(), group='Investigadores')
            G.add_edge(researcher, folio, label='investigador_de')
    
    if not k_layout:
        k_layout = np.divide(1, np.sqrt(G.number_of_nodes()))
    
    pos = nx.spring_layout(G, k=k_layout, iterations=70)
    xs = {k: v[0] for k, v in dict(pos).items()}
    ys = {k: v[1] for k, v in dict(pos).items()}
    nx.set_node_attributes(G, xs, 'x')
    nx.set_node_attributes(G, ys, 'y')
    nx.set_node_attributes(G, 20, 'size')
    
    G_pyvis = Network(
        height="800px",
        width="100%",
        directed=True,
        bgcolor="#222222",
        font_color="#2c3e50"
    )
    G_pyvis.from_nx(G)
    G_pyvis.show_buttons(filter_=['physics', "layout"])
    G_pyvis.barnes_hut(
        gravity=-4_000,
        central_gravity=0,
        spring_length=500,
        spring_strength=0.009,
        damping=0.025,
        overlap=0.5
    )
    G_data = json.loads(G_pyvis.to_json())
    return G_data