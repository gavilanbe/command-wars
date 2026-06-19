"""Pathfinding and range calculations."""

from collections import deque


def _occupant(units, x, y):
    for u in units:
        if u.alive and u.x == x and u.y == y:
            return u
    return None


def compute_reachable(unit, game_map, units):
    """BFS for all tiles a unit can reach within its movement points this turn.

    Tiles occupied by enemy units are not reachable. Tiles occupied by friendly
    units (other than the unit itself) cannot be the *final* destination but may
    be passed through.
    """
    # Dijkstra-ish over a uniform-ish grid using a deque sorted by cost.
    best_cost = {(unit.x, unit.y): 0}
    queue = deque([(unit.x, unit.y, 0)])

    while queue:
        x, y, cost = queue.popleft()
        if cost > best_cost.get((x, y), 1_000_000):
            continue
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = x + dx, y + dy
            if not game_map.in_bounds(nx, ny):
                continue
            tile = game_map.get(nx, ny)
            mc = tile.terrain.move_costs.get(unit.type.move_type)
            if mc is None:
                continue
            other = _occupant(units, nx, ny)
            if other and other.owner != unit.owner:
                continue  # blocked by enemy
            new_cost = cost + mc
            if new_cost > unit.type.movement:
                continue
            if new_cost < best_cost.get((nx, ny), 1_000_000):
                best_cost[(nx, ny)] = new_cost
                queue.append((nx, ny, new_cost))

    # Final reachable set: tiles where unit could END turn (no friendly occupant)
    reachable = set()
    for (x, y) in best_cost:
        if (x, y) == (unit.x, unit.y):
            reachable.add((x, y))
            continue
        other = _occupant(units, x, y)
        if other is None:
            reachable.add((x, y))
    return reachable


def compute_attack_tiles_from(unit, from_x, from_y, game_map):
    """All tiles that `unit` could attack from position (from_x, from_y)."""
    tiles = set()
    minr, maxr = unit.type.min_range, unit.type.max_range
    for dx in range(-maxr, maxr + 1):
        for dy in range(-maxr, maxr + 1):
            d = abs(dx) + abs(dy)
            if minr <= d <= maxr:
                tx, ty = from_x + dx, from_y + dy
                if game_map.in_bounds(tx, ty):
                    tiles.add((tx, ty))
    return tiles


def compute_attack_overlay(unit, game_map, units, reachable):
    """All tiles attackable from any reachable destination.

    Indirect units (artillery) can only attack from their starting position
    (and only if they didn't move this turn).
    """
    if unit.type.indirect:
        if not unit.moved:
            return compute_attack_tiles_from(unit, unit.x, unit.y, game_map)
        return set()
    overlay = set()
    for (mx, my) in reachable:
        overlay |= compute_attack_tiles_from(unit, mx, my, game_map)
    # Remove tiles that are part of reachable (those are highlighted as move)
    overlay -= reachable
    return overlay


def compute_path(unit, game_map, units, target_x, target_y):
    """BFS to find a valid path from unit's position to (target_x, target_y).

    Returns list of (x, y) including start and end, or None if no path.
    """
    # Track predecessors
    visited = {(unit.x, unit.y): None}
    cost_so_far = {(unit.x, unit.y): 0}
    queue = deque([(unit.x, unit.y, 0)])

    while queue:
        x, y, cost = queue.popleft()
        if (x, y) == (target_x, target_y):
            break
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = x + dx, y + dy
            if not game_map.in_bounds(nx, ny):
                continue
            tile = game_map.get(nx, ny)
            mc = tile.terrain.move_costs.get(unit.type.move_type)
            if mc is None:
                continue
            other = _occupant(units, nx, ny)
            if other and other.owner != unit.owner:
                continue
            new_cost = cost + mc
            if new_cost > unit.type.movement:
                continue
            if new_cost < cost_so_far.get((nx, ny), 1_000_000):
                cost_so_far[(nx, ny)] = new_cost
                visited[(nx, ny)] = (x, y)
                queue.append((nx, ny, new_cost))

    if (target_x, target_y) not in visited:
        return None

    # Reconstruct path
    path = []
    cur = (target_x, target_y)
    while cur is not None:
        path.append(cur)
        cur = visited[cur]
    path.reverse()
    return path
