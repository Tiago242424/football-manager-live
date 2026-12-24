# Credits: match wall, cup draw, dressing room, kit options (23 Dec 2026)

Files: `js/matchwall.js`, `css/matchwall.css`, `wall.html`, `js/draw.js`, `css/draw.css`, `js/dynamics.js`, `css/dynamics.css`, additions in `js/kits.js`, `js/kits3d.js`, `css/kits.css`. Everything is served from our own folder; nothing is fetched or built at run time.

## In the game
| Source | Licence | What was taken |
|---|---|---|
| [mourner/simpleheat](https://github.com/mourner/simpleheat) | BSD-2-Clause, (c) 2026 Volodymyr Agafonkin | The heat map: a soft grey stamp for each point, then one look-up from grey to colour. Rewritten for our 21 by 14 grid in `heatmap()` (`js/matchwall.js`) |
| Pictures `media/place/draw-studio.webp`, `draw-ball.webp`, `draw-open.webp`, `draw-slip.webp`, `trophy.webp` | our own, made for this game | The studio, the ball, the slip and our trophy. No real place, club or cup |
| `draw-studio0.webp`, `draw-desk.webp`, `trophy-cut.webp` | ours, cut from the pictures above with OpenCV (Apache-2.0, a tool, not shipped) | The studio with empty bowls, the desk without the slip, the trophy without its background |

## Read for the idea only
- [andrewRowlinson/mplsoccer](https://github.com/andrewRowlinson/mplsoccer) (MIT), `plot_pass_network.py`: passes both ways between two players are one line, and line and marker are sized against the busiest pair and player. Thin pairs are faded there; we leave them out.
- [ML-KULeuven/socceraction](https://github.com/ML-KULeuven/socceraction) (MIT), `play_left_to_right`: one side always plays the same way, so the second half does not turn the map round.
- [Nodlik/StPageFlip](https://github.com/Nodlik/StPageFlip) (MIT), `CanvasRender.ts`: an inner and an outer shadow drawn with the fold. Our slip is folded from strips of the photograph; no code taken.

Cloned and not used: [probberechts/d3-soccer](https://github.com/probberechts/d3-soccer) (BSD-3-Clause), a pitch and a heat map for d3, which we do not ship; [PySport/kloppy](https://github.com/PySport/kloppy) (BSD-3-Clause), a loader for providers' data files.

## Left out
- A presenter and hands: MakeHuman's CC0 body in a CC0 suit was posed for Blender, then dropped before a picture was made. The film is cut without people.

## simpleheat licence
Copyright (c) 2026, Volodymyr Agafonkin. All rights reserved.

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
