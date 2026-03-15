from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.host import Host
from app.models.topology import TopologyLink, TopologyNode, NodeType
from app.schemas.topology import TopologyLinkResponse, TopologyNodeResponse, TopologyNodeUpdate

router = APIRouter(prefix="/topology", tags=["topology"])


@router.get("/stats/")
async def get_topology_stats(db: AsyncSession = Depends(get_db)):
    node_count = await db.execute(select(func.count(TopologyNode.id)))
    link_count = await db.execute(select(func.count(TopologyLink.id)))
    by_type = await db.execute(
        select(TopologyNode.node_type, func.count(TopologyNode.id))
        .group_by(TopologyNode.node_type)
    )
    return {
        "total_nodes": node_count.scalar_one(),
        "total_links": link_count.scalar_one(),
        "nodes_by_type": dict(by_type.all()),
    }


@router.get("/")
async def get_full_topology(db: AsyncSession = Depends(get_db)):
    nodes_result = await db.execute(select(TopologyNode))
    links_result = await db.execute(select(TopologyLink))
    nodes = nodes_result.scalars().all()
    links = links_result.scalars().all()
    return {
        "nodes": [
            {
                "id": n.id,
                "host_id": n.host_id,
                "node_type": n.node_type.value,
                "x_position": n.x_position,
                "y_position": n.y_position,
                "metadata": n.metadata_,
            }
            for n in nodes
        ],
        "links": [
            {
                "id": l.id,
                "source_node_id": l.source_node_id,
                "target_node_id": l.target_node_id,
                "link_type": l.link_type.value,
                "bandwidth_mbps": l.bandwidth_mbps,
                "latency_ms": l.latency_ms,
                "packet_loss_pct": l.packet_loss_pct,
            }
            for l in links
        ],
    }


@router.get("/nodes", response_model=list[TopologyNodeResponse])
async def list_topology_nodes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    query = select(TopologyNode).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/nodes/{node_id}", response_model=TopologyNodeResponse)
async def get_topology_node(node_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TopologyNode).where(TopologyNode.id == node_id))
    node = result.scalar_one_or_none()
    if node is None:
        raise HTTPException(status_code=404, detail="Topology node not found")
    return node


@router.put("/nodes/{node_id}", response_model=TopologyNodeResponse)
async def update_topology_node(
    node_id: int,
    data: TopologyNodeUpdate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(TopologyNode).where(TopologyNode.id == node_id))
    node = result.scalar_one_or_none()
    if node is None:
        raise HTTPException(status_code=404, detail="Topology node not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(node, key, value)
    await db.flush()
    await db.refresh(node)
    return node


@router.delete("/nodes/{node_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_topology_node(node_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TopologyNode).where(TopologyNode.id == node_id))
    node = result.scalar_one_or_none()
    if node is None:
        raise HTTPException(status_code=404, detail="Topology node not found")
    await db.delete(node)


@router.get("/links", response_model=list[TopologyLinkResponse])
async def list_topology_links(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    query = select(TopologyLink).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/discover", status_code=status.HTTP_202_ACCEPTED)
async def discover_topology(db: AsyncSession = Depends(get_db)):
    hosts_result = await db.execute(select(Host))
    hosts = hosts_result.scalars().all()
    created_nodes = 0
    for host in hosts:
        existing = await db.execute(
            select(TopologyNode).where(TopologyNode.host_id == host.id)
        )
        if existing.scalar_one_or_none() is None:
            node = TopologyNode(
                host_id=host.id,
                node_type=NodeType.UNKNOWN,
                x_position=0.0,
                y_position=0.0,
            )
            db.add(node)
            created_nodes += 1
    await db.flush()
    return {"status": "accepted", "nodes_created": created_nodes, "total_hosts": len(hosts)}
