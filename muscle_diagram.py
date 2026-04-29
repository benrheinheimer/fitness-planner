from models import MuscleGroup

DEFAULT = "#3a3a3a"
HIGHLIGHT = "#e53935"
HIGHLIGHT_SECONDARY = "#ef9a9a"
STRUCTURE = "#212121"
STROKE = "#111111"
BG = "#1a1a1a"


def _c(muscle: str, targets: set[str]) -> str:
    return HIGHLIGHT if muscle in targets else DEFAULT


def muscle_svg(targets: list[MuscleGroup] | list[str]) -> str:
    """Return an inline SVG of front + back body views with target muscles highlighted."""
    t = {m.value if isinstance(m, MuscleGroup) else str(m) for m in targets}

    return f"""
<style>
  html, body {{ margin: 0; padding: 0; background: transparent; }}
</style>
<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 440 340" width="100%"
     style="max-width:440px; display:block; background:{BG}; border-radius:8px;">

  <!-- ═══════════════ FRONT VIEW ═══════════════ -->
  <g id="front">

    <!-- Head -->
    <circle cx="100" cy="22" r="17" fill="{STRUCTURE}" stroke="{STROKE}" stroke-width="1"/>
    <!-- Neck -->
    <rect x="92" y="37" width="16" height="12" fill="{STRUCTURE}"/>

    <!-- SHOULDERS (anterior deltoid) -->
    <ellipse cx="55"  cy="62" rx="19" ry="13"
             fill="{_c('shoulders',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <ellipse cx="145" cy="62" rx="19" ry="13"
             fill="{_c('shoulders',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- CHEST (pectorals) — full pec coverage -->
    <path d="M 100 54 L 68 57 L 62 84 L 70 98 L 100 100 Z"
          fill="{_c('chest',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <path d="M 100 54 L 132 57 L 138 84 L 130 98 L 100 100 Z"
          fill="{_c('chest',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- BICEPS (front of upper arms) -->
    <ellipse cx="40"  cy="96" rx="13" ry="24"
             fill="{_c('biceps',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <ellipse cx="160" cy="96" rx="13" ry="24"
             fill="{_c('biceps',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- FOREARMS -->
    <rect x="27" y="124" width="20" height="50" rx="8"
          fill="{_c('forearms',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <rect x="153" y="124" width="20" height="50" rx="8"
          fill="{_c('forearms',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- CORE / ABS -->
    <rect x="76" y="100" width="48" height="56" rx="5"
          fill="{_c('core',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <!-- Ab lines (visual detail) -->
    <line x1="77" y1="119" x2="123" y2="119" stroke="{STROKE}" stroke-width="0.8" opacity="0.6"/>
    <line x1="77" y1="137" x2="123" y2="137" stroke="{STROKE}" stroke-width="0.8" opacity="0.6"/>
    <line x1="100" y1="100" x2="100" y2="156" stroke="{STROKE}" stroke-width="0.8" opacity="0.6"/>

    <!-- Hip -->
    <rect x="72" y="156" width="56" height="14" fill="{STRUCTURE}"/>

    <!-- QUADS (front thighs) -->
    <rect x="72"  y="170" width="26" height="76" rx="8"
          fill="{_c('quads',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <rect x="102" y="170" width="26" height="76" rx="8"
          fill="{_c('quads',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- Knees -->
    <rect x="72"  y="246" width="26" height="8" fill="{STRUCTURE}"/>
    <rect x="102" y="246" width="26" height="8" fill="{STRUCTURE}"/>

    <!-- CALVES (front visible portion) -->
    <rect x="74"  y="254" width="22" height="62" rx="8"
          fill="{_c('calves',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <rect x="104" y="254" width="22" height="62" rx="8"
          fill="{_c('calves',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- Label -->
    <text x="100" y="330" text-anchor="middle"
          font-size="10" fill="#888" font-family="system-ui,sans-serif"
          letter-spacing="1">FRONT</text>
  </g>

  <!-- ═══════════════ BACK VIEW ═══════════════ -->
  <g id="back" transform="translate(220,0)">

    <!-- Head -->
    <circle cx="100" cy="22" r="17" fill="{STRUCTURE}" stroke="{STROKE}" stroke-width="1"/>
    <!-- Neck -->
    <rect x="92" y="37" width="16" height="12" fill="{STRUCTURE}"/>

    <!-- TRAPS (trapezius) — diamond from neck base to mid-back between rear delts -->
    <path d="M 84 40 L 100 44 L 116 40 L 130 66 L 116 74 L 100 66 L 84 74 L 70 66 Z"
          fill="{_c('traps',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- REAR DELTS -->
    <ellipse cx="55"  cy="72" rx="18" ry="12"
             fill="{_c('shoulders',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <ellipse cx="145" cy="72" rx="18" ry="12"
             fill="{_c('shoulders',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- UPPER BACK (rhomboids / mid-traps) — between lats -->
    <path d="M 76 74 L 124 74 L 126 116 L 74 116 Z"
          fill="{_c('upper_back',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- LATS — large wings from armpit down to hip. Key fix: these should be big -->
    <path d="M 70 68 L 66 84 L 42 152 L 68 154 L 76 114 Z"
          fill="{_c('lats',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <path d="M 130 68 L 134 84 L 158 152 L 132 154 L 124 114 Z"
          fill="{_c('lats',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- TRICEPS (back of upper arms) -->
    <ellipse cx="40"  cy="96" rx="13" ry="24"
             fill="{_c('triceps',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <ellipse cx="160" cy="96" rx="13" ry="24"
             fill="{_c('triceps',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- FOREARMS -->
    <rect x="27" y="124" width="20" height="50" rx="8"
          fill="{_c('forearms',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <rect x="153" y="124" width="20" height="50" rx="8"
          fill="{_c('forearms',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- LOWER BACK (erector spinae) -->
    <rect x="78" y="116" width="44" height="38" rx="4"
          fill="{_c('lower_back',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- GLUTES -->
    <ellipse cx="86"  cy="168" rx="16" ry="20"
             fill="{_c('glutes',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <ellipse cx="114" cy="168" rx="16" ry="20"
             fill="{_c('glutes',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- HAMSTRINGS -->
    <rect x="72"  y="188" width="26" height="58" rx="8"
          fill="{_c('hamstrings',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <rect x="102" y="188" width="26" height="58" rx="8"
          fill="{_c('hamstrings',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- Knees -->
    <rect x="72"  y="246" width="26" height="8" fill="{STRUCTURE}"/>
    <rect x="102" y="246" width="26" height="8" fill="{STRUCTURE}"/>

    <!-- CALVES -->
    <rect x="74"  y="254" width="22" height="62" rx="8"
          fill="{_c('calves',t)}" stroke="{STROKE}" stroke-width="1.5"/>
    <rect x="104" y="254" width="22" height="62" rx="8"
          fill="{_c('calves',t)}" stroke="{STROKE}" stroke-width="1.5"/>

    <!-- Label -->
    <text x="100" y="330" text-anchor="middle"
          font-size="10" fill="#888" font-family="system-ui,sans-serif"
          letter-spacing="1">BACK</text>
  </g>

</svg>
""".strip()
