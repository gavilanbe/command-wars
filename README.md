# ⚔️ Command Wars
Estrategia por turnos en la terminal, inspirada en Advance Wars. ¡Conquista el cuartel enemigo!

## ✨ Características
- Combate táctico por turnos sobre mapas de tiles ASCII/Unicode en 80x24
- Unidades variadas: Infantería, Mech, Recon, Tanque y Artillería de fuego indirecto
- Captura de edificios (cuarteles, ciudades, fábricas) que generan £1000 por turno
- Bonus de defensa según el terreno y contraataques automáticos en combate directo
- Oponente CPU con IA heurística
- Pathfinding, superposición de rango de ataque y selección de mapas integrados
- Solo librería estándar de Python (`curses`), sin dependencias externas

## 🚀 Cómo jugar / ejecutar
```bash
python3 main.py
```
Requiere Python 3.8+ en Linux/macOS con una terminal Unicode de al menos 80x24. En Windows: `pip install windows-curses`.

## 🎮 Controles
| Tecla | Acción |
| --- | --- |
| Flechas / `hjkl` | Mover el cursor |
| `Enter` / `Espacio` | Seleccionar unidad, confirmar |
| `Esc` / `Q` | Cancelar / volver |
| `E` | Terminar turno |

Objetivo: captura el cuartel general (HQ) enemigo, o destruye todas sus unidades cuando ya no tenga fábricas para reconstruir.

## 🛠️ Tecnología
- Python 3.8+
- Librería `curses` (terminal)
- Arquitectura modular: motor, render, IA, combate, terreno y mapas separados

## 📦 Parte de mi colección de juegos
Uno más de mis juegos de terminal hechos por hobby. 🎮
