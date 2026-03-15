import math
import random
from datetime import datetime
from typing import Any

from sqlalchemy import select, and_, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.host import Host, Port, PortState
from app.models.probe import TracerouteResult
from app.models.topology import TopologyNode, TopologyLink, NodeType, LinkType


class TopologyDiscovery:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def discover(self) -> dict[str, Any]:
        stmt = select(Host)
        result = await self._db.execute(stmt)
        hosts = result.scalars().all()

        nodes = []
        for host in hosts:
            node = await self._ensure_node(host)
            nodes.append(node)

        links = await self.detect_links()
        positions = self.calculate_layout(nodes, links)

        for node in nodes:
            pos = positions.get(node.id, {"x": 0.0, "y": 0.0})
            node.x_position = pos["x"]
            node.y_position = pos["y"]

        await self._db.flush()

        return {
            "node_count": len(nodes),
            "link_count": len(links),
            "nodes": [self._serialize_node(n) for n in nodes],
            "links": [self._serialize_link(l) for l in links],
        }

    async def _ensure_node(self, host: Host) -> TopologyNode:
        stmt = select(TopologyNode).where(TopologyNode.host_id == host.id)
        result = await self._db.execute(stmt)
        node = result.scalar_one_or_none()

        node_type = await self.infer_node_type(host)

        if node is None:
            node = TopologyNode(
                host_id=host.id,
                node_type=node_type,
                x_position=random.uniform(-100, 100),
                y_position=random.uniform(-100, 100),
                metadata_={"hostname": host.hostname, "ip": host.ip_address},
            )
            self._db.add(node)
            await self._db.flush()
        else:
            node.node_type = node_type
            node.metadata_ = {"hostname": host.hostname, "ip": host.ip_address}

        return node

    async def infer_node_type(self, host: Host) -> NodeType:
        stmt = select(Port).where(
            and_(Port.host_id == host.id, Port.state == PortState.OPEN)
        )
        result = await self._db.execute(stmt)
        open_ports = result.scalars().all()
        port_numbers = {p.port_number for p in open_ports}

        server_ports = {80, 443, 8080, 8443, 3306, 5432, 27017, 6379, 1433, 1521}
        router_ports = {179, 520, 521, 646, 1723}
        switch_indicators = {161, 162}

        if port_numbers & router_ports:
            return NodeType.ROUTER

        server_matches = len(port_numbers & server_ports)
        if server_matches >= 2:
            return NodeType.SERVER

        if port_numbers & switch_indicators and len(port_numbers) < 5:
            return NodeType.SWITCH

        if len(port_numbers) >= 10:
            return NodeType.ROUTER

        if server_matches >= 1:
            return NodeType.SERVER

        if len(port_numbers) <= 3:
            return NodeType.ENDPOINT

        return NodeType.UNKNOWN

    async def detect_links(self) -> list[TopologyLink]:
        await self._db.execute(delete(TopologyLink))
        await self._db.flush()

        traceroute_links = await self._links_from_traceroutes()
        subnet_links = await self._links_from_subnets()

        all_links = traceroute_links + subnet_links
        seen_pairs: set[tuple[int, int]] = set()
        unique_links: list[TopologyLink] = []

        for link in all_links:
            pair = (min(link.source_node_id, link.target_node_id), max(link.source_node_id, link.target_node_id))
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                unique_links.append(link)

        for link in unique_links:
            self._db.add(link)
        await self._db.flush()

        return unique_links

    async def _links_from_traceroutes(self) -> list[TopologyLink]:
        stmt = select(TracerouteResult).where(TracerouteResult.completed == True)
        result = await self._db.execute(stmt)
        traces = result.scalars().all()

        ip_to_node: dict[str, int] = {}
        node_stmt = select(TopologyNode, Host).join(Host, TopologyNode.host_id == Host.id)
        node_result = await self._db.execute(node_stmt)
        for node, host in node_result.all():
            ip_to_node[host.ip_address] = node.id

        links = []
        for trace in traces:
            hops = trace.hops or []
            for i in range(len(hops) - 1):
                src_ip = hops[i].get("ip")
                dst_ip = hops[i + 1].get("ip")
                src_node = ip_to_node.get(src_ip)
                dst_node = ip_to_node.get(dst_ip)
                if src_node and dst_node and src_node != dst_node:
                    avg_rtt = hops[i + 1].get("avg_rtt_ms", 0) - hops[i].get("avg_rtt_ms", 0)
                    link = TopologyLink(
                        source_node_id=src_node,
                        target_node_id=dst_node,
                        link_type=LinkType.LOGICAL,
                        latency_ms=max(0, avg_rtt),
                    )
                    links.append(link)
        return links

    async def _links_from_subnets(self) -> list[TopologyLink]:
        node_stmt = select(TopologyNode, Host).join(Host, TopologyNode.host_id == Host.id)
        result = await self._db.execute(node_stmt)
        node_hosts = result.all()

        subnet_groups: dict[str, list[int]] = {}
        for node, host in node_hosts:
            octets = host.ip_address.split(".")
            if len(octets) == 4:
                subnet = f"{octets[0]}.{octets[1]}.{octets[2]}"
                subnet_groups.setdefault(subnet, []).append(node.id)

        links = []
        for subnet, node_ids in subnet_groups.items():
            if len(node_ids) < 2:
                continue
            gateway_id = node_ids[0]
            for other_id in node_ids[1:]:
                link = TopologyLink(
                    source_node_id=gateway_id,
                    target_node_id=other_id,
                    link_type=LinkType.PHYSICAL,
                    latency_ms=random.uniform(0.1, 2.0),
                )
                links.append(link)
        return links

    def calculate_layout(
        self,
        nodes: list[TopologyNode],
        links: list[TopologyLink],
        iterations: int = 100,
        repulsion: float = 5000.0,
        attraction: float = 0.01,
        damping: float = 0.9,
    ) -> dict[int, dict[str, float]]:
        positions: dict[int, dict[str, float]] = {}
        velocities: dict[int, dict[str, float]] = {}

        for node in nodes:
            positions[node.id] = {"x": node.x_position, "y": node.y_position}
            velocities[node.id] = {"x": 0.0, "y": 0.0}

        link_set = [(l.source_node_id, l.target_node_id) for l in links]
        node_ids = list(positions.keys())

        for _ in range(iterations):
            forces: dict[int, dict[str, float]] = {nid: {"x": 0.0, "y": 0.0} for nid in node_ids}

            for i in range(len(node_ids)):
                for j in range(i + 1, len(node_ids)):
                    n1 = node_ids[i]
                    n2 = node_ids[j]
                    dx = positions[n1]["x"] - positions[n2]["x"]
                    dy = positions[n1]["y"] - positions[n2]["y"]
                    dist_sq = dx * dx + dy * dy
                    if dist_sq < 0.01:
                        dx = random.uniform(-1, 1)
                        dy = random.uniform(-1, 1)
                        dist_sq = dx * dx + dy * dy
                    dist = math.sqrt(dist_sq)
                    force = repulsion / dist_sq
                    fx = (dx / dist) * force
                    fy = (dy / dist) * force
                    forces[n1]["x"] += fx
                    forces[n1]["y"] += fy
                    forces[n2]["x"] -= fx
                    forces[n2]["y"] -= fy

            for src, tgt in link_set:
                if src not in positions or tgt not in positions:
                    continue
                dx = positions[tgt]["x"] - positions[src]["x"]
                dy = positions[tgt]["y"] - positions[src]["y"]
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < 0.01:
                    continue
                force = attraction * dist
                fx = (dx / dist) * force
                fy = (dy / dist) * force
                forces[src]["x"] += fx
                forces[src]["y"] += fy
                forces[tgt]["x"] -= fx
                forces[tgt]["y"] -= fy

            for nid in node_ids:
                velocities[nid]["x"] = (velocities[nid]["x"] + forces[nid]["x"]) * damping
                velocities[nid]["y"] = (velocities[nid]["y"] + forces[nid]["y"]) * damping
                positions[nid]["x"] += velocities[nid]["x"]
                positions[nid]["y"] += velocities[nid]["y"]

        for nid in positions:
            positions[nid]["x"] = round(positions[nid]["x"], 2)
            positions[nid]["y"] = round(positions[nid]["y"], 2)

        return positions

    async def update_topology(self) -> dict[str, Any]:
        return await self.discover()

    async def get_topology(self) -> dict[str, Any]:
        node_stmt = select(TopologyNode)
        result = await self._db.execute(node_stmt)
        nodes = result.scalars().all()

        link_stmt = select(TopologyLink)
        result = await self._db.execute(link_stmt)
        links = result.scalars().all()

        return {
            "node_count": len(nodes),
            "link_count": len(links),
            "nodes": [self._serialize_node(n) for n in nodes],
            "links": [self._serialize_link(l) for l in links],
        }

    def _serialize_node(self, node: TopologyNode) -> dict:
        return {
            "id": node.id,
            "host_id": node.host_id,
            "node_type": node.node_type.value,
            "x": node.x_position,
            "y": node.y_position,
            "metadata": node.metadata_,
        }

    def _serialize_link(self, link: TopologyLink) -> dict:
        return {
            "id": link.id,
            "source_node_id": link.source_node_id,
            "target_node_id": link.target_node_id,
            "link_type": link.link_type.value,
            "latency_ms": link.latency_ms,
        }
