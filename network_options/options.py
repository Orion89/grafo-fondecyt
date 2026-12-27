height_ = '100%'
width_ = '100%'

nodes_ = {
    # atributos uniformes (antes redundantes en cada uno de los 2700 nodos; A4)
    'color': '#97c2fc',
    'shape': 'dot',
    'font': {'color': '#2c3e50'},
}

edges_ = {
    # smooth False: aristas rectas (sin nodos soporte en la física) = más rendimiento
    'smooth': False,
}

physics_ = {
    # Etapa 2: grafo estático con posiciones precomputadas. initPhysics hace fit
    # aunque la física esté OFF (verificado en el bundle) -> carga instantánea y
    # cero CPU en pan/zoom/drag. El drag no "regresa" (esperado en grafo estático).
    'enabled': False,
    'barnesHut': {
        'gravitationalConstant': -2_500,
        'centralGravity': 0.3,
        'springLength': 120,
        'springConstant': 0.009,
        'damping': 0.09,
        'avoidOverlap': 0
    },
    'stabilization': {
        'iterations': 400
    }
}

manipulation_ = {
    'enabled': False,
    'initiallyActive': False,
#     'addNode': """function(nodeData,callback) {
#       nodeData.label = 'hello world';
#       callback(nodeData);
# }""",
    'addEdge': False,
    'addNode': False,
    'editNode': None,
    'editEdge': False,
    'deleteNode': False,
    'deleteEdge': False,
}

interaction_ = {
    'hover': True,
    'hoverConnectedEdges': True,
    'tooltipDelay': 200,
    'hideEdgesOnDrag': True,
    # 'multiselect': True,
    # 'keyboard': {
    #     'enabled': True,
    #     'bindToWindow': False,
    #     'autoFocus': True,
    # },
    # 'navigationButtons': True,
}

layout_ = {
    # posiciones precomputadas en servidor: Kamada-Kawai sobra
    'improvedLayout': False,
}

configure_ = {
    'enabled': False,
    'showButton': False,
}

default_options_ = dict(
    autoResize=True,
    # height=height_,
    # width=width_,
    configure=configure_,
    nodes=nodes_,
    edges=edges_,
    layout=layout_,
    interaction=interaction_,
    manipulation=manipulation_,
    physics=physics_, 
)