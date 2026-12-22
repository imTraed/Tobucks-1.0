from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from ..models import Movie, Genre

def compute_recommendations(user) -> list:
    """
    Calcula las películas recomendadas para un usuario basadas en sus géneros favoritos.
    
    Algoritmo:
    1. Obtiene el conjunto de IDs de géneros preferidos del usuario
    2. Para cada película, calcula una puntuación (score) = cantidad de géneros coincidentes
    3. Ordena las películas por puntuación descendente (más géneros coincidentes primero)
    4. Si empatan en puntuación, ordena alfabéticamente por título
    5. Retorna solo las películas con puntuación > 0 (que comparten al menos 1 género)
    
    Args:
        user: Objeto Usuario con sus preferencias de género
        
    Returns:
        list: Lista de objetos Movie ordenados por relevancia (mejor primero)
    """
    
    # Comprobar si el usuario tiene preferencias seleccionadas
    if not user.preferences.all():
        # Si no hay preferencias, retornar lista vacía
        return []
    
    # Crear un conjunto (set) de IDs de géneros preferidos para búsqueda rápida
    # La comprensión de conjunto es más eficiente que una lista
    preferred_genre_ids = {pref.genre_id for pref in user.preferences.all()}
    
    # Lista para almacenar tuplas (puntuación, película)
    scores = []
    
    # Iterar sobre todas las películas en la base de datos
    for movie in Movie.objects.prefetch_related('genres').all():
        # Crear un conjunto de IDs de géneros que tiene esta película
        movie_genre_ids = {g.id for g in movie.genres.all()}
        
        # Calcular la puntuación como la intersección de conjuntos
        # & es el operador de intersección (elementos en ambos conjuntos)
        # len(...) cuenta cuántos géneros coinciden
        score = len(preferred_genre_ids & movie_genre_ids)
        
        # Si hay al menos 1 género coincidente, agregar a la lista de puntuaciones
        if score > 0:
            scores.append((score, movie))
    
    # Ordenar por puntuación descendente (-x[0]) y luego alfabéticamente por título
    # Esta ordenación garantiza resultados consistentes cuando dos películas tienen la misma puntuación
    scores.sort(key=lambda x: (-x[0], x[1].title))
    
    # Retornar solo los objetos Movie (descartar las puntuaciones)
    return [m for (_, m) in scores]


# Ruta para mostrar las recomendaciones del usuario
# @login_required asegura que solo usuarios autenticados pueden acceder
@login_required
def recommendations(request):
    """
    Renderiza la página de recomendaciones personalizadas.
    
    Obtiene las películas recomendadas del usuario actual y las muestra
    junto con un gráfico de visualización de géneros.
    """
    
    # Calcular las películas recomendadas para el usuario actual
    movies = compute_recommendations(request.user)
    
    # Renderizar la plantilla recommendations.html con las películas
    return render(request, "recommendations.html", {"movies": movies})


# Ruta para obtener los datos del gráfico en formato JSON
# @login_required asegura que solo usuarios autenticados pueden acceder
@login_required
def graph_data(request):
    """
    Proporciona los datos del gráfico de películas y géneros en formato JSON.
    
    Construye un gráfico bipartito donde:
    - Nodos: películas, géneros y el usuario actual
    - Aristas: conexiones entre películas y sus géneros, usuario y sus géneros preferidos
    
    Luego aplica BFS (Búsqueda en Amplitud) desde el nodo del usuario para
    filtrar solo los nodos y aristas alcanzables (componente conexa).
    
    Returns:
        JSON con estructura: {
            "nodes": [{"id": "...", "label": "...", "type": "..."}],
            "links": [{"source": "...", "target": "..."}]
        }
    """
    
    # Diccionario para almacenar todos los nodos del gráfico
    # Clave: ID único del nodo, Valor: propiedades del nodo (id, label, type)
    nodes = {}
    
    # Lista para almacenar todas las aristas (conexiones) del gráfico
    links = []

    # Agregar nodos de género a partir de la base de datos
    for genre in Genre.objects.all():
        # Crear ID único para el género: "g" + ID numérico
        nid = f"g{genre.id}"
        # Crear el nodo con su ID, etiqueta visible y tipo
        nodes[nid] = {"id": nid, "label": genre.name, "type": "genre"}

    # Agregar nodos de películas y aristas (conexiones película-género)
    for movie in Movie.objects.prefetch_related('genres').all():
        # Crear ID único para la película: "m" + ID numérico
        mid = f"m{movie.id}"
        # Crear el nodo película con su ID, título, tipo y poster
        nodes[mid] = {
            "id": mid, 
            "label": movie.title, 
            "type": "movie",
            "poster": movie.poster  # Incluir la ruta del poster
        }
        
        # Para cada género de esta película, crear una arista
        for genre in movie.genres.all():
            # ID del género ya creado
            gid = f"g{genre.id}"
            # Agregar arista: película → género
            links.append({"source": mid, "target": gid})

    # Crear nodo para el usuario actual
    # Usar "u" + ID de usuario como ID único
    user_node_id = f"u{request.user.id}"
    # Crear el nodo usuario con su ID, nombre de usuario y tipo
    nodes[user_node_id] = {"id": user_node_id, "label": request.user.username, "type": "user"}
    
    # Obtener el conjunto de IDs de géneros preferidos del usuario
    preferred_genre_ids = {pref.genre_id for pref in request.user.preferences.all()}
    
    # Para cada género preferido, crear una arista usuario → género
    for gid in preferred_genre_ids:
        # Crear ID del género
        genre_nid = f"g{gid}"
        # Comprobar si el género existe en el gráfico (seguridad)
        if genre_nid in nodes:
            # Agregar arista: usuario → género preferido
            links.append({"source": user_node_id, "target": genre_nid})

    # Construir lista de adyacencia para traversal (recorrido) del gráfico
    # Cada nodo mapea a sus nodos vecinos (conexiones bidireccionales)
    adj = {nid: set() for nid in nodes}
    
    # Completar la lista de adyacencia con las aristas
    for link in links:
        # Nodo de origen
        s = link["source"]
        # Nodo destino
        t = link["target"]
        
        # Agregar conexiones bidireccionales (el gráfico es no dirigido)
        if s in adj and t in adj:
            # s está conectado a t
            adj[s].add(t)
            # t está conectado a s
            adj[t].add(s)

    # Realizar BFS (Búsqueda en Amplitud) desde el nodo del usuario
    # para encontrar todos los nodos alcanzables
    reachable = set()  # Conjunto para almacenar nodos ya visitados/alcanzables
    
    # Comprobar si el nodo del usuario existe en el gráfico
    if user_node_id in adj:
        # Inicializar cola con el nodo del usuario
        queue = [user_node_id]
        
        # Mientras haya nodos por procesar
        while queue:
            # Obtener el primer nodo de la cola
            cur = queue.pop(0)
            
            # Si ya fue procesado, saltar
            if cur in reachable:
                continue
            
            # Marcar como visitado/alcanzable
            reachable.add(cur)
            
            # Para cada vecino del nodo actual
            for neigh in adj.get(cur, ()):
                # Si el vecino no ha sido visitado, agregarlo a la cola
                if neigh not in reachable:
                    queue.append(neigh)

    # Filtrar nodos para incluir solo los alcanzables desde el usuario
    filtered_nodes = [nodes[nid] for nid in reachable]
    
    # Filtrar aristas para incluir solo aquellas cuyos nodos son alcanzables
    # Una arista se incluye si ambos extremos están en el conjunto reachable
    filtered_links = [l for l in links if l["source"] in reachable and l["target"] in reachable]

    # Retornar los datos filtrados en formato JSON
    # D3.js recibirá estos datos en el cliente para renderizar el gráfico
    return JsonResponse({"nodes": filtered_nodes, "links": filtered_links})
