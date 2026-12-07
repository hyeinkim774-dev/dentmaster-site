"""Locked palette for "Hail Before the Wedding".

Five base colours (cobalt, salmon skin, cream, ochre, brick) plus their
one-step shadow/light tones. Everything in the film is drawn from this list.
"""
INK = '#170b08'      # warm black-brown main line
FINE = '#4d140a'     # thinnest marks, used semi-transparent

# 1. cobalt blue
COBALT = '#3a55b4'
COBALT_D = '#26388a'
COBALT_L = '#7d93d8'
COBALT_XL = '#b4c3ea'
# 2. salmon skin (everyone shares it)
SKIN = '#ea8468'
SKIN_D = '#c35a49'
SKIN_L = '#f7ad90'
# 3. cream / lilac light
CREAM = '#f2e3c2'
CREAM_D = '#d8c299'
LILAC = '#d6c8ec'    # eye whites, lilac sky tints
LILAC_D = '#a99cd0'
# 4. ochre accent
OCHRE = '#e1a43c'
OCHRE_D = '#b57a25'
OCHRE_L = '#f3cd7c'
# 5. brick accent
BRICK = '#b8432e'
BRICK_D = '#862c1f'
BRICK_L = '#da7a5c'

# derived scene tones (tints/shades of the five)
SKY_DAY = '#a9c2e8'
SHADOW_VIOLET = '#7f7ab8'
SUN = '#f5dba8'
NIGHT_LIGHT = '#eea08c'
NIGHT_SHADOW = '#2b3c8c'
STORM = '#9d9cc4'
STEEL = '#c9cde0'
STEEL_D = '#8e93b4'
GOLD = '#f2c14e'
WHITE = '#fbf3e1'

def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(int(round(x * (1 - t) + y * t)) for x, y in zip(a, b))
