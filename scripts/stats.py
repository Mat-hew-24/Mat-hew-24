"""Render the profile's GitHub activity display from a contributionsCollection."""

import json
import math
import sys


# Each row is a six-bit mask for one line of the dot-matrix display.
DIGITS = {
    "0": (30, 33, 33, 33, 33, 33, 33, 33, 30),
    "1": (4, 12, 20, 4, 4, 4, 4, 4, 31),
    "2": (30, 33, 1, 1, 6, 8, 16, 32, 63),
    "3": (30, 33, 1, 1, 14, 1, 1, 33, 30),
    "4": (2, 6, 10, 18, 34, 34, 63, 2, 2),
    "5": (63, 32, 32, 62, 1, 1, 1, 33, 30),
    "6": (14, 16, 32, 32, 62, 33, 33, 33, 30),
    "7": (63, 1, 2, 2, 4, 4, 8, 8, 8),
    "8": (30, 33, 33, 33, 30, 33, 33, 33, 30),
    "9": (30, 33, 33, 33, 31, 1, 1, 2, 28),
    ",": (0, 0, 0, 0, 0, 0, 0, 16, 16, 32),
}


def display(value, x, y, width, pitch=8.5):
    """Draw circular LEDs instead of relying on a font hosted elsewhere."""
    digits = f"{value:,}"
    columns = sum(4 if char == "," else 8 for char in digits) - 2
    pitch = min(pitch, width / columns)
    dots = []
    offset = -(columns - 1) / 2
    for char in digits:
        for row, mask in enumerate(DIGITS[char]):
            for col in range(6):
                if mask & (32 >> col):
                    dots.append(f"M{offset + col:g} {row}h.001")
        offset += 4 if char == "," else 8
    return (f'<path transform="translate({x} {y}) scale({pitch:.3f})" '
            f'stroke="#f5f5f1" stroke-linecap="round" stroke-width=".78" d="{"".join(dots)}"/>')


def render(stats):
    calendar = stats["contributionCalendar"]
    days = [d["contributionCount"] for week in calendar["weeks"]
            for d in week["contributionDays"]][-365:]
    if not days:
        raise ValueError("No contribution data")
    active = sum(count > 0 for count in days)
    total = sum(days)
    commits = stats["totalCommitContributions"]
    pulls = stats["totalPullRequestContributions"]
    # The illuminated part of the dial represents the share of active days.
    angle = 2 * math.pi * active / len(days)
    led_x, led_y = 163 + 121 * math.sin(angle), 156 - 121 * math.cos(angle)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="312" viewBox="0 0 1200 312" role="img" aria-labelledby="title desc">
  <title id="title">GitHub activity over the past year</title>
  <desc id="desc">{total:,} contributions on {active} days, {commits:,} commits and {pulls:,} pull requests.</desc>
  <defs>
    <pattern id="mesh" width="8" height="8" patternUnits="userSpaceOnUse">
      <circle cx="4" cy="4" r="1.3" fill="#3c3c3c"/>
    </pattern>
    <g id="screw" stroke="#414141" stroke-width="1.5">
      <circle r="6" fill="#181818"/><path d="M-3 3L3 -3"/>
    </g>
  </defs>
  <rect x="1" y="1" width="1198" height="310" rx="34" fill="#111" stroke="#393939" stroke-width="2"/>
  <path fill="url(#mesh)" d="M32 8H258Q318 8 318 68V244Q318 304 258 304H32Q8 304 8 280V32Q8 8 32 8Z"/>
  <g fill="none" stroke="#343434" stroke-width="2">
    <path d="M280 2V18L318 56V256L280 294V310M318 83H1198M318 282H1089L1110 261H1198"/>
    <path d="M655 114V250M919 114V250" stroke-dasharray="2 6"/>
  </g>
  <use href="#screw" x="26" y="26"/><use href="#screw" x="26" y="286"/>
  <use href="#screw" x="1174" y="26"/><use href="#screw" x="1174" y="286"/>
  <g transform="translate(163 156)">
    <circle r="141" fill="#141414" stroke="#393939" stroke-width="2"/>
    <circle r="132" fill="none" stroke="#565656" stroke-width="4" stroke-dasharray="1 5.48"/>
    <circle r="121" fill="none" stroke="#353535" stroke-width="10"/>
    <circle r="121" fill="none" stroke="#f4f4f0" stroke-width="10" transform="rotate(-90)"
            stroke-dasharray="{121 * angle:.2f} 761"/>
    <path d="M0-111V-130M96 55L113 65M-96 55L-113 65" stroke="#141414" stroke-width="6"/>
    <circle r="107" fill="#101010" stroke="#333"/>
  </g>
  <circle cx="{led_x:.2f}" cy="{led_y:.2f}" r="10" fill="#ff3930" stroke="#151515" stroke-width="3"/>
  <g font-family="Arial, Helvetica, sans-serif" text-anchor="middle" fill="#ededeb">
    {display(active, 163, 105, 165, 7.5)}
    <text x="163" y="204" font-size="25">Active days</text>
    {display(total, 485, 129, 290)}
    {display(commits, 787, 129, 225)}
    {display(pulls, 1050, 129, 208)}
    <g font-size="28">
      <text x="485" y="244">Contributions</text>
      <text x="787" y="244">Commits</text>
      <text x="1050" y="244">Pull requests</text>
    </g>
  </g>
  <circle cx="359" cy="44" r="8.5" fill="#ff382f"/>
  <g font-family="ui-monospace, 'Liberation Mono', monospace" font-size="21" letter-spacing="2">
    <text x="382" y="52" fill="#f8f8f6">GITHUB ACTIVITY</text>
    <text x="1143" y="52" text-anchor="end" fill="#b6b6b4">LAST 12 MONTHS</text>
  </g>
</svg>'''


if __name__ == "__main__":
    print(render(json.load(sys.stdin)["data"]["user"]["contributionsCollection"]))
