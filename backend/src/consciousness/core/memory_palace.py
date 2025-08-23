"""Memory Palace Module for Consciousness Engine"""

import json
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
import logging
from datetime import datetime, timedelta
import threading
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class MemoryNode:
    """Represents a single memory node in the memory palace."""
    id: str
    content: Dict[str, Any]
    timestamp: datetime
    importance: float
    emotional_weight: float
    connections: List[str]
    location: Tuple[float, float, float]  # 3D coordinates in memory palace
    tags: List[str]
    decay_factor: float = 1.0


class MemoryPalace:
    """Advanced memory storage and retrieval system for consciousness data."""
    
    def __init__(self, storage_path: str = "./memory_storage"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.memories: Dict[str, MemoryNode] = {}
        self.spatial_index: Dict[Tuple[float, float, float], str] = {}
        self.tag_index: Dict[str, List[str]] = {}
        self.emotional_index: Dict[float, List[str]] = {}
        
        self.lock = threading.RLock()
        self.max_capacity = 10000
        self.decay_rate = 0.001
        
        self._load_memories()
        
    async def initialize(self):
        """Initialize the memory palace system"""
        logger.info("🧠 Initializing Memory Palace...")
        
        # Ensure storage is ready
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize any required resources
        self._load_memories()
        
        logger.info(f"✅ Memory Palace initialized with {len(self.memories)} memories")
        return self
        
    def store_memory(self, content: Dict[str, Any], importance: float = 1.0,
                    emotional_weight: float = 0.5, tags: List[str] = None) -> str:
        """Store a new memory in the palace."""
        if tags is None:
            tags = []
            
        memory_id = self._generate_memory_id()
        timestamp = datetime.now()
        
        # Find optimal location in 3D space
        location = self._find_optimal_location(emotional_weight, importance)
        
        memory_node = MemoryNode(
            id=memory_id,
            content=content,
            timestamp=timestamp,
            importance=importance,
            emotional_weight=emotional_weight,
            connections=[],
            location=location,
            tags=tags
        )
        
        with self.lock:
            self.memories[memory_id] = memory_node
            self.spatial_index[location] = memory_id
            self._update_indices(memory_node)
            
            # Check capacity and perform cleanup if needed
            if len(self.memories) > self.max_capacity:
                self._cleanup_memories()
                
        self._save_memory(memory_node)
        return memory_id
    
    def retrieve_memory(self, memory_id: str) -> Optional[MemoryNode]:
        """Retrieve a specific memory by ID."""
        try:
            with self.lock:
                memory = self.memories.get(memory_id)
                if memory:
                    # Update access time and decay
                    memory.decay_factor *= (1 - self.decay_rate)
                    return memory
            return None
        except Exception as e:
            logger.error(f"Error retrieving memory {memory_id}: {e}")
            return None
    
    def search_memories(self, query: Dict[str, Any], limit: int = 10) -> List[MemoryNode]:
        """Search memories based on various criteria."""
        results = []
        
        try:
            with self.lock:
                # Search by tags
                if 'tags' in query:
                    tag_results = set()
                    for tag in query['tags']:
                        if tag in self.tag_index:
                            tag_results.update(self.tag_index[tag])
                    results.extend([self.memories[mid] for mid in tag_results])
                
                # Search by emotional weight range
                if 'emotional_range' in query:
                    min_weight, max_weight = query['emotional_range']
                    for weight, memory_ids in self.emotional_index.items():
                        if min_weight <= weight <= max_weight:
                            results.extend([self.memories[mid] for mid in memory_ids])
                
                # Search by spatial proximity
                if 'location' in query and 'radius' in query:
                    nearby_memories = self._find_memories_in_radius(query['location'], query['radius'])
                    results.extend(nearby_memories)
                
                # Sort by relevance (importance * decay_factor)
                results = sorted(
                    results,
                    key=lambda m: m.importance * m.decay_factor,
                    reverse=True
                )[:limit]
                
        except Exception as e:
            logger.error(f"Error searching memories: {e}")
            results = []
            
        return results
    
    def create_connection(self, memory_id1: str, memory_id2: str) -> bool:
        """Create a connection between two memories."""
        try:
            with self.lock:
                if memory_id1 in self.memories and memory_id2 in self.memories:
                    if memory_id2 not in self.memories[memory_id1].connections:
                        self.memories[memory_id1].connections.append(memory_id2)
                    if memory_id1 not in self.memories[memory_id2].connections:
                        self.memories[memory_id2].connections.append(memory_id1)
                    return True
            return False
        except Exception as e:
            logger.error(f"Error creating connection between {memory_id1} and {memory_id2}: {e}")
            return False
    
    def get_memory_graph(self, memory_id: str, depth: int = 2) -> Dict[str, Any]:
        """Get a graph of connected memories."""
        try:
            if memory_id not in self.memories:
                return {}
                
            visited = set()
            graph = {'nodes': [], 'edges': []}
            
            def _build_graph(current_id: str, current_depth: int):
                if current_depth <= 0 or current_id in visited:
                    return
                    
                visited.add(current_id)
                memory = self.memories[current_id]
                
                graph['nodes'].append({
                    'id': memory.id,
                    'content': memory.content,
                    'importance': memory.importance,
                    'emotional_weight': memory.emotional_weight,
                    'location': memory.location
                })
                
                for connected_id in memory.connections:
                    if connected_id in self.memories:
                        graph['edges'].append({
                            'source': current_id,
                            'target': connected_id
                        })
                        _build_graph(connected_id, current_depth - 1)
            
            _build_graph(memory_id, depth)
            return graph
            
        except Exception as e:
            logger.error(f"Error building memory graph for {memory_id}: {e}")
            return {}
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get statistics about the memory palace."""
        try:
            with self.lock:
                return {
                    'total_memories': len(self.memories),
                    'storage_path': str(self.storage_path),
                    'max_capacity': self.max_capacity,
                    'current_utilization': len(self.memories) / self.max_capacity,
                    'unique_tags': len(self.tag_index),
                    'emotional_range': {
                        'min': min(self.emotional_index.keys()) if self.emotional_index else 0,
                        'max': max(self.emotional_index.keys()) if self.emotional_index else 0
                    }
                }
        except Exception as e:
            logger.error(f"Error getting memory stats: {e}")
            return {}

    async def query_memories(self, query: Dict[str, Any], limit: int = 10) -> List[Dict[str, Any]]:
        """Query memories with a simplified interface (alias for search_memories)."""
        memories = await self.search_memories_async(query, limit)
        return [await self._memory_to_dict_async(memory) for memory in memories]

    async def search_memories_async(self, query: Dict[str, Any], limit: int = 10) -> List[MemoryNode]:
        """Async version of search_memories."""
        return self.search_memories(query, limit)

    async def _memory_to_dict_async(self, memory: MemoryNode) -> Dict[str, Any]:
        """Async version of memory to dict conversion."""
        return self._memory_to_dict(memory)

    def _memory_to_dict(self, memory: MemoryNode) -> Dict[str, Any]:
        """Convert MemoryNode to dictionary format."""
        return {
            'id': memory.id,
            'content': memory.content,
            'timestamp': memory.timestamp.isoformat(),
            'importance': memory.importance,
            'emotional_weight': memory.emotional_weight,
            'connections': memory.connections,
            'location': memory.location,
            'tags': memory.tags
        }
    
    def _generate_memory_id(self) -> str:
        """Generate a unique memory ID."""
        return f"mem_{int(datetime.now().timestamp())}_{np.random.randint(1000, 9999)}"
    
    def _find_optimal_location(self, emotional_weight: float, importance: float) -> Tuple[float, float, float]:
        """Find optimal 3D location based on emotional weight and importance."""
        x = np.random.uniform(-10, 10)
        y = emotional_weight * 10
        z = importance * 5
        
        while (x, y, z) in self.spatial_index:
            x += np.random.uniform(-0.1, 0.1)
            y += np.random.uniform(-0.1, 0.1)
            z += np.random.uniform(-0.1, 0.1)
            
        return (round(x, 3), round(y, 3), round(z, 3))
    
    def _update_indices(self, memory: MemoryNode):
        """Update all indices with new memory."""
        for tag in memory.tags:
            if tag not in self.tag_index:
                self.tag_index[tag] = []
            self.tag_index[tag].append(memory.id)
        
        rounded_weight = round(memory.emotional_weight, 1)
        if rounded_weight not in self.emotional_index:
            self.emotional_index[rounded_weight] = []
        self.emotional_index[rounded_weight].append(memory.id)
    
    def _find_memories_in_radius(self, center: Tuple[float, float, float], radius: float) -> List[MemoryNode]:
        """Find all memories within a given radius of a point."""
        memories_in_radius = []
        cx, cy, cz = center
        
        for location, memory_id in self.spatial_index.items():
            x, y, z = location
            distance = np.sqrt((x - cx)**2 + (y - cy)**2 + (z - cz)**2)
            if distance <= radius and memory_id in self.memories:
                memories_in_radius.append(self.memories[memory_id])
                
        return memories_in_radius
    
    def _cleanup_memories(self):
        """Remove least important memories when capacity is reached."""
        if not self.memories:
            return
            
        sorted_memories = sorted(
            self.memories.values(),
            key=lambda m: m.importance * m.decay_factor
        )
        
        to_remove = sorted_memories[:max(1, len(sorted_memories) // 10)]
        
        for memory in to_remove:
            self._remove_memory(memory.id)
    
    def _remove_memory(self, memory_id: str):
        """Remove a memory from all indices."""
        if memory_id not in self.memories:
            return
            
        memory = self.memories[memory_id]
        
        if memory.location in self.spatial_index:
            del self.spatial_index[memory.location]
        
        for tag in memory.tags:
            if tag in self.tag_index and memory_id in self.tag_index[tag]:
                self.tag_index[tag].remove(memory_id)
        
        rounded_weight = round(memory.emotional_weight, 1)
        if rounded_weight in self.emotional_index and memory_id in self.emotional_index[rounded_weight]:
            self.emotional_index[rounded_weight].remove(memory_id)
        
        del self.memories[memory_id]
    
    def _save_memory(self, memory: MemoryNode):
        """Save memory to persistent storage."""
        try:
            file_path = self.storage_path / f"{memory.id}.json"
            with open(file_path, 'w') as f:
                json.dump({
                    'id': memory.id,
                    'content': memory.content,
                    'timestamp': memory.timestamp.isoformat(),
                    'importance': memory.importance,
                    'emotional_weight': memory.emotional_weight,
                    'connections': memory.connections,
                    'location': memory.location,
                    'tags': memory.tags,
                    'decay_factor': memory.decay_factor
                }, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving memory {memory.id}: {e}")
    
    def _load_memories(self):
        """Load memories from persistent storage."""
        try:
            for file_path in self.storage_path.glob("*.json"):
                try:
                    with open(file_path, 'r') as f:
                        data = json.load(f)
                        
                    memory = MemoryNode(
                        id=data['id'],
                        content=data['content'],
                        timestamp=datetime.fromisoformat(data['timestamp']),
                        importance=data['importance'],
                        emotional_weight=data['emotional_weight'],
                        connections=data['connections'],
                        location=tuple(data['location']),
                        tags=data['tags'],
                        decay_factor=data.get('decay_factor', 1.0)
                    )
                    
                    self.memories[memory.id] = memory
                    self.spatial_index[memory.location] = memory.id
                    self._update_indices(memory)
                    
                except Exception as e:
                    logger.error(f"Error loading memory from {file_path}: {e}")
                    
        except Exception as e:
            logger.error(f"Error loading memories: {e}")
