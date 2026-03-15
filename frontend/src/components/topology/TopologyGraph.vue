<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as d3 from 'd3'
import type { TopologyNode, TopologyLink, TopologyData } from '@/types'

const props = defineProps<{
  data: TopologyData
}>()

const emit = defineEmits<{
  nodeClick: [node: TopologyNode]
}>()

const svgRef = ref<SVGSVGElement | null>(null)
let simulation: d3.Simulation<any, any> | null = null

const nodeColors: Record<string, string> = {
  router: '#58a6ff',
  switch: '#bc8cff',
  server: '#3fb950',
  endpoint: '#d29922',
  unknown: '#8b949e'
}

const linkStyles: Record<string, string> = {
  physical: '#30363d',
  logical: '#58a6ff',
  vpn: '#bc8cff'
}

function buildGraph() {
  if (!svgRef.value) return
  const svg = d3.select(svgRef.value)
  svg.selectAll('*').remove()

  const width = svgRef.value.clientWidth
  const height = svgRef.value.clientHeight

  const g = svg.append('g')

  const zoom = d3.zoom<SVGSVGElement, unknown>()
    .scaleExtent([0.3, 5])
    .on('zoom', (event) => {
      g.attr('transform', event.transform)
    })

  svg.call(zoom)

  const nodes = props.data.nodes.map(n => ({ ...n }))
  const links = props.data.links.map(l => ({ ...l }))

  simulation = d3.forceSimulation(nodes as any)
    .force('link', d3.forceLink(links as any).id((d: any) => d.id).distance(120))
    .force('charge', d3.forceManyBody().strength(-300))
    .force('center', d3.forceCenter(width / 2, height / 2))
    .force('collision', d3.forceCollide().radius(30))

  const link = g.append('g')
    .selectAll('line')
    .data(links)
    .join('line')
    .attr('stroke', (d: any) => linkStyles[d.type] || '#30363d')
    .attr('stroke-width', 2)
    .attr('stroke-opacity', 0.6)
    .attr('stroke-dasharray', (d: any) => d.type === 'vpn' ? '5,5' : 'none')

  const node = g.append('g')
    .selectAll('g')
    .data(nodes)
    .join('g')
    .attr('cursor', 'pointer')
    .on('click', (_event: any, d: any) => {
      const original = props.data.nodes.find(n => n.id === d.id)
      if (original) emit('nodeClick', original)
    })
    .call(d3.drag<any, any>()
      .on('start', (event: any, d: any) => {
        if (!event.active) simulation?.alphaTarget(0.3).restart()
        d.fx = d.x
        d.fy = d.y
      })
      .on('drag', (event: any, d: any) => {
        d.fx = event.x
        d.fy = event.y
      })
      .on('end', (event: any, d: any) => {
        if (!event.active) simulation?.alphaTarget(0)
        d.fx = null
        d.fy = null
      })
    )

  node.append('circle')
    .attr('r', 16)
    .attr('fill', (d: any) => nodeColors[d.type] || '#8b949e')
    .attr('stroke', '#0d1117')
    .attr('stroke-width', 2)
    .attr('opacity', (d: any) => d.status === 'down' ? 0.4 : 0.9)

  node.append('text')
    .text((d: any) => d.label || d.ip || '')
    .attr('dy', 28)
    .attr('text-anchor', 'middle')
    .attr('fill', '#8b949e')
    .attr('font-size', '10px')
    .attr('font-family', 'Inter, sans-serif')

  node.append('text')
    .text((d: any) => {
      const typeChar: Record<string, string> = { router: 'R', switch: 'S', server: 'H', endpoint: 'E', unknown: '?' }
      return typeChar[d.type] || '?'
    })
    .attr('text-anchor', 'middle')
    .attr('dy', 4)
    .attr('fill', 'white')
    .attr('font-size', '11px')
    .attr('font-weight', '700')
    .attr('font-family', 'Inter, sans-serif')

  simulation.on('tick', () => {
    link
      .attr('x1', (d: any) => d.source.x)
      .attr('y1', (d: any) => d.source.y)
      .attr('x2', (d: any) => d.target.x)
      .attr('y2', (d: any) => d.target.y)

    node.attr('transform', (d: any) => `translate(${d.x},${d.y})`)
  })
}

watch(() => props.data, () => {
  buildGraph()
}, { deep: true })

onMounted(() => {
  buildGraph()
})

onUnmounted(() => {
  simulation?.stop()
})
</script>

<template>
  <div class="topology-graph-wrapper">
    <svg ref="svgRef" class="topology-svg"></svg>
  </div>
</template>

<style scoped>
.topology-graph-wrapper {
  width: 100%;
  height: 500px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.topology-svg {
  width: 100%;
  height: 100%;
}
</style>
