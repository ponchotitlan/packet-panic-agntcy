#!/usr/bin/env python3
"""Inject the animated "soft glow" background into build/deck/index.html.

Run after `kit.py deck`:  python3 add_glow.py
Idempotent: re-running replaces the previous injection.
"""
import re
import sys
from pathlib import Path

PAGE = Path(__file__).parent / "build" / "deck" / "index.html"
START, END = "<!--glow:start-->", "<!--glow:end-->"

BLOCK = START + r"""
<style>
#glow{position:fixed;inset:0;width:100vw;height:100vh;z-index:0;pointer-events:none}
</style>
<canvas id="glow" aria-hidden="true"></canvas>
<script>
(function(){
  var c=document.getElementById('glow'),x=c.getContext('2d'),W=0,H=0,S=.5;
  /* [x, y, radius (x min side), rgb, alpha, speed, phase] */
  var orbs=[[.78,.28,.42,'251,175,69',.26,.11,0],[.25,.78,.55,'24,122,220',.40,.09,2],[.92,.88,.38,'91,180,255',.28,.13,4]];
  function size(){W=Math.round(innerWidth*S);H=Math.round(innerHeight*S);c.width=W;c.height=H}
  function draw(t){
    x.clearRect(0,0,W,H);
    for(var i=0;i<orbs.length;i++){
      var o=orbs[i],
          px=W*(o[0]+Math.sin(t*o[5]+o[6])*.12),
          py=H*(o[1]+Math.cos(t*o[5]*1.3+o[6])*.18),
          r=Math.min(W,H)*o[2]*1.6,
          g=x.createRadialGradient(px,py,0,px,py,r);
      g.addColorStop(0,'rgba('+o[3]+','+o[4]+')');
      g.addColorStop(1,'rgba('+o[3]+',0)');
      x.fillStyle=g;x.fillRect(0,0,W,H);
    }
  }
  size();addEventListener('resize',function(){size();draw(last)});
  var last=0,still=matchMedia('(prefers-reduced-motion:reduce)').matches||/[?&]shot=\d+/.test(location.search);
  if(still){draw(0);return}
  function frame(ms){last=ms/1000;draw(last);if(!document.hidden)requestAnimationFrame(frame)}
  document.addEventListener('visibilitychange',function(){if(!document.hidden)requestAnimationFrame(frame)});
  requestAnimationFrame(frame);
})();
</script>
""" + END


def main():
    html = PAGE.read_text(encoding="utf-8")
    html = re.sub(re.escape(START) + r".*?" + re.escape(END), "", html, flags=re.S)
    if "<body>" not in html:
        sys.exit("no <body> found in " + str(PAGE))
    html = html.replace("<body>", "<body>\n" + BLOCK, 1)
    PAGE.write_text(html, encoding="utf-8")
    print("glow injected into", PAGE)


main()
