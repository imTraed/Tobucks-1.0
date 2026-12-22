/**
 * graph.js - Visualización de gráfico de películas y géneros
 *
 * Este script obtiene el gráfico de películas/géneros del servidor
 * y lo renderiza usando D3.js con un layout de fuerza dirigida.
 * Los nodos representan películas, géneros y el usuario,
 * cada uno con un color y tamaño diferente.
 */

// Ejecutar código cuando el DOM esté completamente cargado
document.addEventListener('DOMContentLoaded', function () {
  // Obtener referencia al contenedor donde irá el gráfico
  const container = document.getElementById('graph');
  // Si no existe el contenedor, salir de la función
  if (!container) {
    return;
  }

  // Obtener los datos del gráfico desde el servidor (endpoint /recommendations/graph.json)
  fetch('/recommendations/graph.json')
    // Convertir la respuesta a JSON
    .then((response) => response.json())
    // Procesar los datos del gráfico
    .then((data) => {
      // Obtener el ancho del contenedor en píxeles
      const width = container.clientWidth;
      // Obtener el alto del contenedor en píxeles
      const height = container.clientHeight;

      // Crear elemento SVG (lienzo vectorial) usando D3
      const svg = d3
        .select('#graph')  // Seleccionar el contenedor #graph
        .append('svg')  // Agregar un elemento SVG
        .attr('width', width)  // Establecer ancho del SVG
        .attr('height', height)  // Establecer alto del SVG
        .style('border', '1px solid #000000ff')  // Borde negro
        .style('background-color', '#f9f9f9');  // Fondo gris claro

      // Crear un grupo (g) para aplicar transformaciones de zoom y desplazamiento
      const g = svg.append('g');

      // Crear la simulación de fuerzas que posiciona los nodos
      const simulation = d3
        .forceSimulation(data.nodes)  // Simular las fuerzas sobre los nodos
        .force(
          'link',  // Fuerza que mantiene los enlaces juntos
          d3.forceLink(data.links)  // Usar los enlaces del gráfico
            .id((d) => d.id)  // Identificador único de cada nodo
            .distance(150)  // Distancia ideal entre nodos conectados (píxeles)
        )
        .force('charge', d3.forceManyBody().strength(-400))  // Repulsión entre nodos
        .force('center', d3.forceCenter(width / 2, height / 2))  // Atracción al centro
        .force('collide', d3.forceCollide().radius(60));  // Evitar que los nodos se superpongan

      // Dibujar los enlaces (líneas entre nodos)
      const link = g
        .append('g')  // Agrupar todos los enlaces
        .attr('stroke', '#ccc')  // Color gris claro de los enlaces
        .attr('stroke-opacity', 0.8)  // Transparencia parcial
        .selectAll('line')  // Seleccionar todas las líneas (antes de ser creadas)
        .data(data.links)  // Vincular los datos de enlaces
        .enter()  // Entrar en el flujo de datos (crear nuevos elementos)
        .append('line')  // Crear una línea para cada enlace
        .attr('stroke-width', 2.5);  // Grosor de las líneas

      // Dibujar los nodos (círculos que representan películas/géneros/usuario)
      const node = g
        .append('g')  // Agrupar todos los nodos
        .selectAll('g')  // Seleccionar todos los grupos (antes de ser creados)
        .data(data.nodes)  // Vincular los datos de nodos
        .enter()  // Entrar en el flujo de datos
        .append('g')  // Crear un grupo para cada nodo
        .call(
          // Hacer los nodos arrastrables
          d3
            .drag()  // Crear un comportamiento de arrastre
            .on('start', (event, d) => {
              // Cuando comienza el arrastre
              if (!event.active) simulation.alphaTarget(0.3).restart();  // Reiniciar simulación
              d.fx = d.x;  // Fijar posición X del nodo
              d.fy = d.y;  // Fijar posición Y del nodo
            })
            .on('drag', (event, d) => {
              // Mientras se arrastra
              d.fx = event.x;  // Actualizar X según el movimiento del ratón
              d.fy = event.y;  // Actualizar Y según el movimiento del ratón
            })
            .on('end', (event, d) => {
              // Cuando termina el arrastre
              if (!event.active) simulation.alphaTarget(0);  // Detener simulación
              d.fx = null;  // Liberar la posición X
              d.fy = null;  // Liberar la posición Y
            })
        );

      // Crear círculos para nodos no-película (géneros y usuario)
      node
        .filter((d) => d.type !== 'movie')
        .append('circle')  // Agregar círculo a cada nodo
        .attr('r', (d) => (d.type === 'user' ? 18 : 14))  // Radio: más grande si es usuario
        .attr('fill', (d) => {
          // Color según tipo de nodo
          if (d.type === 'user') return '#f4c937';  // Usuario: amarillo
          return '#000000ff';  // Género: negro
        })
        .attr('stroke', '#fff')  // Borde blanco
        .attr('stroke-width', 2.5)  // Grosor del borde
        .style('filter', 'drop-shadow(0 2px 4px rgba(0,0,0,0.2))');  // Sombra suave

      // Crear imágenes para nodos de películas
      node
        .filter((d) => d.type === 'movie')
        .append('image')  // Agregar imagen a cada nodo de película
        .attr('xlink:href', (d) => d.poster ? `/static/${d.poster}` : '')  // URL de la imagen
        .attr('x', -30)  // Posición X del centro de la imagen
        .attr('y', -40)  // Posición Y del centro de la imagen
        .attr('width', 60)  // Ancho de la imagen en píxeles
        .attr('height', 80)  // Alto de la imagen en píxeles
        .style('filter', 'drop-shadow(0 2px 4px rgba(0,0,0,0.3))')  // Sombra suave
        .style('clip-path', 'inset(0)')  // Asegurar que la imagen no se desborde

      // Agregar texto (etiqueta) a cada nodo
      node
        .append('text')  // Agregar texto a cada nodo
        .text((d) => d.label)  // Mostrar el nombre del nodo (película/género/usuario)
        .attr('x', 0)  // Posición X relativa al nodo
        .attr('y', (d) => d.type === 'movie' ? 55 : 0)  // Posición Y diferente según tipo
        .attr('text-anchor', 'middle')  // Centrar el texto horizontalmente
        .attr('dy', (d) => d.type === 'movie' ? '0.35em' : '0.35em')  // Ajuste vertical del texto
        .style('font-size', (d) => {
          // Tamaño diferente según tipo
          if (d.type === 'user') return '0.9rem';
          if (d.type === 'movie') return '0.65rem';
          return '0.75rem';
        })
        .style('font-weight', 'bold')  // Texto en negrilla
        .style('fill', (d) => d.type === 'movie' ? '#000' : '#fff')  // Texto negro para películas, blanco para otros
        .style('pointer-events', 'none')  // No interceptar eventos del ratón
        .style('text-shadow', (d) => d.type === 'movie' ? 'none' : '1px 1px 2px rgba(0,0,0,0.3)')  // Sombra solo para no-películas
        .style('word-wrap', 'break-word')  // Envolver texto largo
        .style('max-width', '70px')  // Ancho máximo para el texto

      // Agregar evento click a cada nodo
      node.on('click', (_, d) => {
        // Cuando se hace click en un nodo, mostrar sus datos en la consola
        console.log('Node clicked:', d);
      });

      // Actualizar posiciones de nodos y enlaces en cada iteración de la simulación
      simulation.on('tick', () => {
        // Actualizar las coordenadas de los enlaces
        link
          .attr('x1', (d) => d.source.x)  // X del nodo origen
          .attr('y1', (d) => d.source.y)  // Y del nodo origen
          .attr('x2', (d) => d.target.x)  // X del nodo destino
          .attr('y2', (d) => d.target.y);  // Y del nodo destino

        // Actualizar la posición de los nodos
        node.attr('transform', (d) => `translate(${d.x},${d.y})`);
      });

      // Agregar funcionalidad de zoom y desplazamiento
      const zoom = d3.zoom()  // Crear comportamiento de zoom
        .on('zoom', (event) => {
          // Cuando se hace zoom o se desplaza
          g.attr('transform', event.transform);  // Aplicar la transformación al grupo
        });

      // Aplicar el comportamiento de zoom al SVG
      svg.call(zoom);

      // Establecer zoom inicial (escala 1 = 100%)
      svg.call(zoom.transform, d3.zoomIdentity.translate(0, 0).scale(1));
    })
    // Manejar errores si la obtención de datos falla
    .catch((error) => {
      // Mostrar error en la consola del navegador
      console.error('Error loading graph data:', error);
    });
});