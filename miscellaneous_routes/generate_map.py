from flask import Blueprint, redirect, url_for

import networkx as nx
import osmnx as ox

import os
import pickle

from extensions import map_path

generate_map_bp = Blueprint('generate_map_bp', __name__)

@generate_map_bp.route('/generate_map/<district>')
def generate_map(district):

    district = district.split('_')
    district = ' '.join(district)

    district_map_path = os.path.join(map_path, f'{district}.pkl')

    district_map = ox.graph_from_place(district, network_type = 'drive')
    pickle.dump(district_map, open(district_map_path, 'wb'))

    return redirect(url_for('index'))
