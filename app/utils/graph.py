"""
Utilities for constructing and analysing graphs of movies and genres.

The functions in this module use NetworkX to build a bipartite graph
where movies and genres are represented as nodes and edges connect
movies to the genres they belong to.  Although the application
currently uses a simple scoring algorithm for recommendations, this
module can be extended with more sophisticated graph algorithms in
the future.
"""

import networkx as nx

from ..models.models import Movie, Genre


def build_movie_genre_graph() -> nx.Graph:
    """Construct a bipartite graph of movies and genres.

    The resulting graph has node attributes ``type`` which is either
    ``"movie"`` or ``"genre"``.  Edges connect a movie to each of
    its genres.

    Returns:
        A NetworkX graph.
    """
    G = nx.Graph()
    # Add genre nodes
    for genre in Genre.objects.all():
        G.add_node(f"g{genre.id}", label=genre.name, type="genre")
    # Add movie nodes and edges
    for movie in Movie.objects.prefetch_related('genres').all():
        movie_node = f"m{movie.id}"
        G.add_node(movie_node, label=movie.title, type="movie")
        for genre in movie.genres.all():
            genre_node = f"g{genre.id}"
            G.add_edge(movie_node, genre_node)
    return G