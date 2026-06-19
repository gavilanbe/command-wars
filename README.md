<div align="center">

<img src="docs/screenshots/01-title.png" alt="Command Wars" width="640">

# ⚔️ Command Wars

**Estrategia táctica por turnos en la terminal, al estilo Advance Wars.**

![lenguaje](https://img.shields.io/badge/Python-3.8+-3776ab?style=flat-square)
![terminal](https://img.shields.io/badge/terminal-TUI-444?style=flat-square)
![deps](https://img.shields.io/badge/curses-2e8038?style=flat-square)
![licencia](https://img.shields.io/badge/licencia-MIT-e8b050?style=flat-square)

</div>

---

## ⚔️ Qué es esto

Command Wars es un juego de estrategia por turnos que se juega entero dentro de la terminal, inspirado en la saga Advance Wars. Mueves tus unidades sobre un mapa de tiles ASCII/Unicode, capturas edificios para financiar tu ejército y libras combates tácticos contra una CPU con IA heurística. El objetivo: arrasar con el enemigo o capturar su cuartel general (HQ).

Cada unidad —Infantería, Mech, Recon, Tanque y Artillería— tiene su propio rango de movimiento, ataque y comportamiento. El terreno otorga bonus de defensa, los edificios capturados generan £1000 por turno y el combate directo provoca contraataques automáticos. Todo con pathfinding, superposición de rango de ataque y selección de mapas integrada.

## 🎮 Cómo se juega

| Tecla | Acción |
|---|---|
| Flechas / `hjkl` | Mover el cursor |
| `Enter` / `Espacio` | Seleccionar unidad, confirmar |
| `Esc` / `Q` | Cancelar / volver |
| `E` | Terminar turno |

**Objetivo:** captura el cuartel general (HQ) enemigo, o destruye todas sus unidades cuando ya no le queden fábricas para reconstruir.

## 🚀 Cómo ejecutar

```bash
git clone https://github.com/gavilanbe/command-wars.git
cd command-wars
python3 main.py
```

Requiere Python 3.8+ en Linux/macOS con una terminal Unicode de al menos 80x24. En Windows: `pip install windows-curses`.

## 📸 Captura

![gameplay](docs/screenshots/02-play.png)

## 🛠️ Bajo el capó

- Python 3.8+ con la librería estándar `curses` (sin dependencias externas).
- Arquitectura modular: motor de juego, render, IA, combate, terreno, pathfinding y datos de mapas separados en módulos.
- Economía de captura de edificios (£1000/turno), bonus de defensa por terreno y contraataques automáticos en combate directo.
- Oponente CPU con IA heurística.

## 📦 Créditos

Parte de mi colección de juegos. Publicado por [**@gavilanbe**](https://github.com/gavilanbe).

## 📄 Licencia

[MIT](LICENSE)
