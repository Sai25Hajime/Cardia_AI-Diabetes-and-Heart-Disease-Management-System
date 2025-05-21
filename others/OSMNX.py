import osmnx as ox
import networkx as nx

import matplotlib.pyplot as plt

def heuristic(a, b):
    a = map._node[a]
    b = map._node[b]

    x1, y1 = (a['x'], a['y'])
    x2, y2 = (b['x'], b['y'])

    return abs(x1-x2) + abs(y1-y2)
    
location = 'Mumbai Suburban, India'
map = ox.graph_from_place(location, network_type = 'drive')

fig, ax = ox.plot_graph(map, bgcolor = 'black', edge_color = 'white', \
                        node_size = 0)

'''
coords = ((72.84466698179337, 19.192848977753393), \
          (72.86299783031716, 19.214593275934945))
'''

'''
coords = ((72.84466698179337, 19.192848977753393), \
          (72.83491218541711, 18.922011801292115))
'''


coords = ((72.8446669, 19.1928489), \
          (72.8629978, 19.2145932))

start = ox.nearest_nodes(map, coords[0][0], coords[0][1])
end = ox.nearest_nodes(map, coords[1][0], coords[1][1])

route = nx.astar_path(map, start, end, heuristic, 'length')

fig, ax = ox.plot_graph_route(map, route, node_size = 0.5)

route_map = ox.routing.route_to_gdf(map, route, weight = 'length').explore()

route_map_html = route_map._repr_html_()
route_map.save('Map.html')
